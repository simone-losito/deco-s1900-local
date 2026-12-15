"""Optional isolated TMP backend; HTTP remains the default."""
from __future__ import annotations

import asyncio
import json
from pathlib import Path

from homeassistant.const import CONF_HOST, CONF_PASSWORD
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import DecoAuthError, DecoConnectionError, DecoS1900Api
from .const import CONF_TMP_EMAIL, CONF_TMP_FINGERPRINT


def create_api(hass, data):
    if data.get(CONF_TMP_EMAIL):
        return DecoTmpApi(
            hass.config.path("deco_tmp_runtime", "venv", "bin", "python"),
            str(Path(__file__).with_name("tmp_worker.py")),
            data,
        )
    return DecoS1900Api(
        session=async_get_clientsession(hass),
        host=data[CONF_HOST],
        password=data[CONF_PASSWORD],
    )


class DecoTmpApi:
    def __init__(self, executable, worker, data):
        self.executable = executable
        self.worker = worker
        self._credentials = {
            "host": data[CONF_HOST],
            "password": data[CONF_PASSWORD],
            "email": data[CONF_TMP_EMAIL],
            "host_key_sha256": data[CONF_TMP_FINGERPRINT],
        }
        self._lock = asyncio.Lock()

    async def _run(self, operation, **kwargs):
        async with self._lock:
            try:
                process = await asyncio.create_subprocess_exec(
                    self.executable, "-I", self.worker,
                    stdin=asyncio.subprocess.PIPE,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.DEVNULL,
                )
            except OSError:
                raise DecoConnectionError("Isolated TMP runtime not available") from None
            try:
                output, _ = await asyncio.wait_for(
                    process.communicate(json.dumps({
                        **self._credentials, "operation": operation, **kwargs
                    }).encode()), timeout=150
                )
            except BaseException:
                if process.returncode is None:
                    process.kill()
                    await process.wait()
                raise
            if process.returncode:
                raise DecoConnectionError("TMP worker failed")
            try:
                response = json.loads(output)
            except ValueError:
                raise DecoConnectionError("Invalid TMP response") from None
            if not response.get("ok"):
                if response.get("error") == "AuthenticationException":
                    raise DecoAuthError("TMP authentication failed")
                raise DecoConnectionError("TMP operation failed: " + str(response.get("error", "Unknown")))
            return response["data"]

    async def probe(self):
        return await self._run("probe")

    async def get_all(self):
        return await self._run("poll")

    async def set_guest(self, enabled):
        return await self._run("set_guest", enabled=enabled)
