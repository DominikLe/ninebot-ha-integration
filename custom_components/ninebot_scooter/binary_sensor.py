"""Scooter connectivity."""
from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity

from .connection import ConnectionEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Online(entry, "online")])


class Online(ConnectionEntity, BinarySensorEntity):
    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY

    @property
    def is_on(self):
        return self.connection.online
