"""Standalone TMP worker. Secrets are passed over stdin, never argv."""
from __future__ import annotations

import contextlib
import io
import json
import re
import sys
import time

BANDS = ("band2_4", "band5_1")


def snapshot(deco):
    wifi = deco.get("wifi_bands_info")
    result = {}
    for network in ("host", "guest"):
        result[network] = {}
        for band in BANDS:
            enabled = wifi[band][network]["enable"]
            if not isinstance(enabled, bool):
                raise ValueError("Invalid WiFi state")
            result[network][band] = enabled
    return result


def set_guest(deco, enabled):
    if not isinstance(enabled, bool):
        raise ValueError("Invalid command")
    before = snapshot(deco)
    expected = dict.fromkeys(BANDS, enabled)
    if before["guest"] == expected:
        return
    deco.set("guest_network_set", {
        band: {"guest": {"enable": enabled}} for band in BANDS
    }, confirm=True)
    for _ in range(10):
        time.sleep(3)
        current = snapshot(deco)
        if current["host"] != before["host"]:
            raise RuntimeError("Host WiFi state changed")
        if current["guest"] == expected:
            return
    raise RuntimeError("Guest WiFi not confirmed")


def run(request):
    from pydeco import DecoClient
    import paramiko

    if paramiko.__version__ != "4.0.0":
        raise RuntimeError("Unsupported Paramiko version")
    fingerprint = request["host_key_sha256"]
    if not re.fullmatch(r"[0-9a-f]{64}", fingerprint):
        raise ValueError("Host key fingerprint required")
    deco = DecoClient(
        host=request["host"], email=request["email"],
        password=request["password"], host_key_sha256=fingerprint,
        timeout=15,
    )
    try:
        deco.connect()
        operation = request["operation"]
        if operation == "probe":
            return deco.get_devices()
        if operation == "set_guest":
            set_guest(deco, request["enabled"])
            return {"confirmed": True}
        if operation != "poll":
            raise ValueError("Unknown operation")
        return {
            "device_list": deco.get_devices(),
            "clients": deco.get("client_list"),
            "wan": deco.get("wan_lan_status"),
            "lan": deco.get("lan_ip"),
            "wireless": deco.get("wifi_bands_info"),
        }
    finally:
        deco.close()


if __name__ == "__main__":
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            data = run(json.load(sys.stdin))
        print(json.dumps({"ok": True, "data": data}))
    except Exception as err:
        print(json.dumps({"ok": False, "error": type(err).__name__}))
