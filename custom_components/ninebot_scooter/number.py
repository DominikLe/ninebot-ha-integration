"""Duration of the next pause."""
from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import UnitOfTime

from .connection import ConnectionEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([PauseMinutes(entry, "pause_minutes")])


class PauseMinutes(ConnectionEntity, NumberEntity):
    _attr_native_min_value = 1
    _attr_native_max_value = 1440
    _attr_native_step = 1
    _attr_native_unit_of_measurement = UnitOfTime.MINUTES
    _attr_mode = NumberMode.BOX

    @property
    def native_value(self):
        return self.connection.minutes

    async def async_set_native_value(self, value):
        self.connection.minutes = int(value)
        self.connection.save()
