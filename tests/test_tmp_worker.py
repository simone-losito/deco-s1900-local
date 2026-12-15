"""Offline tests: no network or real credentials."""
import copy
import runpy
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
worker = runpy.run_path(str(ROOT / "custom_components/deco_s1900_local/tmp_worker.py"))
set_guest = worker["set_guest"]
snapshot = worker["snapshot"]
BANDS = worker["BANDS"]


class FakeDeco:
    def __init__(self, guest=False, apply=True, alter_host=False):
        self.wifi = {b: {"host": {"enable": True}, "guest": {"enable": guest}} for b in BANDS}
        self.writes = []
        self.apply = apply
        self.alter_host = alter_host

    def get(self, name):
        assert name == "wifi_bands_info"
        return copy.deepcopy(self.wifi)

    def set(self, name, payload, *, confirm):
        self.writes.append((name, payload, confirm))
        if self.apply:
            for band in BANDS:
                self.wifi[band]["guest"].update(payload[band]["guest"])
        if self.alter_host:
            self.wifi[BANDS[0]]["host"]["enable"] = False


class WorkerTests(unittest.TestCase):
    @patch("time.sleep")
    def test_on_off(self, _sleep):
        deco = FakeDeco()
        for enabled in (True, False):
            set_guest(deco, enabled)
            self.assertEqual(snapshot(deco)["guest"], dict.fromkeys(BANDS, enabled))
        self.assertEqual(len(deco.writes), 2)
        for name, payload, confirm in deco.writes:
            self.assertEqual(name, "guest_network_set")
            self.assertTrue(confirm)
            self.assertEqual(set(payload), set(BANDS))
            self.assertTrue(all(set(item) == {"guest"} for item in payload.values()))

    def test_noop(self):
        deco = FakeDeco()
        set_guest(deco, False)
        self.assertEqual(deco.writes, [])

    @patch("time.sleep")
    def test_not_confirmed(self, _sleep):
        with self.assertRaises(RuntimeError):
            set_guest(FakeDeco(apply=False), True)

    @patch("time.sleep")
    def test_host_change_detected(self, _sleep):
        with self.assertRaises(RuntimeError):
            set_guest(FakeDeco(alter_host=True), True)

    def test_bad_input(self):
        deco = FakeDeco()
        with self.assertRaises(ValueError):
            set_guest(deco, "true")
        self.assertEqual(deco.writes, [])

    def test_bad_response(self):
        deco = FakeDeco()
        deco.wifi[BANDS[0]]["guest"]["enable"] = "false"
        with self.assertRaises(ValueError):
            set_guest(deco, True)
        self.assertEqual(deco.writes, [])
