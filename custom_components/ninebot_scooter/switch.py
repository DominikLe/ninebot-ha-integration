"""Automatic BLE connection and temporary pause."""
from homeassistant.components.switch import SwitchEntity

from .connection import ConnectionEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([ConnectionSwitch(entry, key) for key in ("auto_connect", "pause")])


class ConnectionSwitch(ConnectionEntity, SwitchEntity):
    @property
    def is_on(self):
        if self.translation_key == "pause":
            return self.connection.until is not None
        return self.connection.enabled

    @property
    def extra_state_attributes(self):
        if self.translation_key == "pause" and self.connection.until:
            return {"pause_until": self.connection.until.isoformat()}
        return {}

    async def async_turn_on(self, **kwargs):
        await self.connection.set_switch(self.translation_key, True)

    async def async_turn_off(self, **kwargs):
        await self.connection.set_switch(self.translation_key, False)
