"""Config flow for Deco S1900 Local."""
from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.config_entries import ConfigFlowResult
from homeassistant.const import CONF_HOST, CONF_PASSWORD
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .api import DecoAuthError, DecoConnectionError
from .tmp_api import create_api
from .const import (
    CONF_SCAN_INTERVAL,
    CONF_TMP_EMAIL,
    CONF_TMP_FINGERPRINT,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MIN_SCAN_INTERVAL,
)

PASSWORD_SELECTOR = TextSelector(
    TextSelectorConfig(type=TextSelectorType.PASSWORD, autocomplete="current-password")
)


def _credentials(user_input: dict[str, Any]) -> dict[str, Any]:
    data = {
        CONF_HOST: user_input[CONF_HOST].strip(),
        CONF_PASSWORD: user_input[CONF_PASSWORD],
    }
    email = user_input.get(CONF_TMP_EMAIL, "").strip()
    fingerprint = user_input.get(CONF_TMP_FINGERPRINT, "").strip().lower()
    if email or fingerprint:
        if not email or len(fingerprint) != 64 or any(
            c not in "0123456789abcdef" for c in fingerprint
        ):
            raise ValueError("Both TMP email and SHA-256 fingerprint are required")
        data.update({CONF_TMP_EMAIL: email, CONF_TMP_FINGERPRINT: fingerprint})
    return data


async def _validate_input(hass, data: dict[str, Any]) -> dict[str, Any]:
    """Validate credentials and return discovered information."""
    host = data[CONF_HOST]
    api = create_api(hass, data)
    data = await api.probe()
    result = data.get("result", data) if isinstance(data, dict) else {}
    nodes = result.get("device_list", []) if isinstance(result, dict) else []
    master = next((node for node in nodes if node.get("role") == "master"), None)
    return {
        "title": f"Deco S1900 {host}",
        "unique_id": (master or {}).get("device_id") or host,
    }


class DecoS1900ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle Deco S1900 configuration."""

    VERSION = 1

    async def async_step_user(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            try:
                credentials = _credentials(user_input)
                info = await _validate_input(self.hass, credentials)
            except ValueError:
                errors["base"] = "invalid_tmp_settings"
            except DecoAuthError:
                errors["base"] = "invalid_auth"
            except DecoConnectionError:
                errors["base"] = "cannot_connect"
            except Exception:
                errors["base"] = "unknown"
            else:
                await self.async_set_unique_id(info["unique_id"])
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=info["title"],
                    data=credentials,
                    options={
                        CONF_SCAN_INTERVAL: DEFAULT_SCAN_INTERVAL,
                    },
                )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_HOST): str,
                    vol.Required(CONF_PASSWORD): PASSWORD_SELECTOR,
                    vol.Optional(CONF_TMP_EMAIL): str,
                    vol.Optional(CONF_TMP_FINGERPRINT): str,
                }
            ),
            errors=errors,
        )

    async def async_step_reauth(
        self,
        entry_data: dict[str, Any],
    ) -> ConfigFlowResult:
        """Start reauthentication."""
        self._reauth_entry = self.hass.config_entries.async_get_entry(
            self.context["entry_id"]
        )
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> ConfigFlowResult:
        """Confirm updated password."""
        errors: dict[str, str] = {}
        entry = self._reauth_entry

        if user_input is not None:
            password = user_input[CONF_PASSWORD]
            try:
                info = await _validate_input(self.hass, {**entry.data, CONF_PASSWORD: password})
                if entry.unique_id not in (None, entry.data[CONF_HOST], info["unique_id"]):
                    errors["base"] = "different_mesh"
            except DecoAuthError:
                errors["base"] = "invalid_auth"
            except DecoConnectionError:
                errors["base"] = "cannot_connect"
            except Exception:
                errors["base"] = "unknown"
            else:
                if not errors:
                    self.hass.config_entries.async_update_entry(
                        entry,
                        data={**entry.data, CONF_PASSWORD: password},
                    )
                    await self.hass.config_entries.async_reload(entry.entry_id)
                    return self.async_abort(reason="reauth_successful")

        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema({vol.Required(CONF_PASSWORD): PASSWORD_SELECTOR}),
            errors=errors,
        )

    async def async_step_reconfigure(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> ConfigFlowResult:
        """Allow changing host and password."""
        entry = self.hass.config_entries.async_get_entry(self.context["entry_id"])
        errors: dict[str, str] = {}

        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            try:
                credentials = _credentials(user_input)
                info = await _validate_input(self.hass, credentials)
                if entry.unique_id not in (None, entry.data[CONF_HOST], info["unique_id"]):
                    errors["base"] = "different_mesh"
            except ValueError:
                errors["base"] = "invalid_tmp_settings"
            except DecoAuthError:
                errors["base"] = "invalid_auth"
            except DecoConnectionError:
                errors["base"] = "cannot_connect"
            except Exception:
                errors["base"] = "unknown"
            else:
                if not errors:
                    self.hass.config_entries.async_update_entry(
                        entry,
                        data=credentials,
                        title=f"Deco S1900 {host}",
                    )
                    await self.hass.config_entries.async_reload(entry.entry_id)
                    return self.async_abort(reason="reconfigure_successful")

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_HOST,
                        default=entry.data[CONF_HOST],
                    ): str,
                    vol.Required(CONF_PASSWORD): PASSWORD_SELECTOR,
                    vol.Optional(CONF_TMP_EMAIL, default=entry.data.get(CONF_TMP_EMAIL, "")): str,
                    vol.Optional(CONF_TMP_FINGERPRINT, default=entry.data.get(CONF_TMP_FINGERPRINT, "")): str,
                }
            ),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> config_entries.OptionsFlow:
        """Create the options flow."""
        return DecoS1900OptionsFlow()


class DecoS1900OptionsFlow(config_entries.OptionsFlowWithReload):
    """Manage optional integration settings."""

    async def async_step_init(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data=user_input)

        schema = vol.Schema(
            {
                vol.Required(
                    CONF_SCAN_INTERVAL,
                    default=self.config_entry.options.get(
                        CONF_SCAN_INTERVAL,
                        DEFAULT_SCAN_INTERVAL,
                    ),
                ): vol.All(
                    vol.Coerce(int),
                    vol.Range(min=MIN_SCAN_INTERVAL, max=3600),
                ),
            }
        )

        return self.async_show_form(
            step_id="init",
            data_schema=schema,
        )
