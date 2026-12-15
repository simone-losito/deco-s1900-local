"""Guest WiFi switch, available only with explicitly configured TMP."""
from homeassistant.components.switch import SwitchEntity
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .helpers import guest_status
from .tmp_api import DecoTmpApi


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]
    if isinstance(coordinator.api, DecoTmpApi):
        async_add_entities([DecoGuestSwitch(coordinator, entry)])


class DecoGuestSwitch(CoordinatorEntity, SwitchEntity):
    _attr_name = "Guest WiFi"
    _attr_icon = "mdi:wifi-lock-open"

    def __init__(self, coordinator, entry):
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_guest_wifi_switch"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": "Deco S1900 Mesh",
            "manufacturer": "TP-Link",
            "model": "Deco S1900",
        }

    @property
    def available(self):
        return super().available and guest_status(self.coordinator.data or {}) in ("On", "Off", "Partial")

    @property
    def is_on(self):
        return guest_status(self.coordinator.data or {}) in ("On", "Partial")

    async def _change(self, enabled):
        try:
            await self.coordinator.api.set_guest(enabled)
        except Exception as err:
            raise HomeAssistantError("Guest WiFi command not confirmed") from err
        finally:
            await self.coordinator.async_refresh()

    async def async_turn_on(self, **kwargs):
        await self._change(True)

    async def async_turn_off(self, **kwargs):
        await self._change(False)
