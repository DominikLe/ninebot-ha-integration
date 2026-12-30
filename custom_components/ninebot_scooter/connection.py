"""Per-scooter connection state and controls."""
from __future__ import annotations

import asyncio
from datetime import datetime, timedelta

from ninebot_ble import NinebotBleSensor, SensorUpdate

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity import DeviceInfo, Entity
from homeassistant.helpers.event import async_call_later, async_track_point_in_utc_time
from homeassistant.util import dt as dt_util


class Connection:
    """Keep automatic connections separate from passive Bluetooth discovery."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, data: NinebotBleSensor):
        self.hass = hass
        self.entry = entry
        self.data = data
        self.enabled = entry.options.get("auto_connect", True)
        self.minutes = entry.options.get("pause_minutes", 30)
        self.until = dt_util.parse_datetime(entry.options.get("pause_until", ""))
        self.online = False
        self.last_seen = None
        self.listeners = set()
        self._lock = asyncio.Lock()
        self._closed = False
        self._expiry = None
        self._timeout = None
        if self.until and self.until > dt_util.utcnow():
            self._schedule_resume()
        else:
            self.until = None

    @property
    def allowed(self):
        return self.enabled and not self.until and not self._closed

    def _notify(self):
        for listener in tuple(self.listeners):
            listener()

    def save(self):
        options = dict(self.entry.options)
        options.update(auto_connect=self.enabled, pause_minutes=self.minutes)
        if self.until:
            options["pause_until"] = self.until.isoformat()
        else:
            options.pop("pause_until", None)
        self.hass.config_entries.async_update_entry(self.entry, options=options)
        self._notify()

    def _schedule_resume(self):
        self._expiry = async_track_point_in_utc_time(self.hass, self._resume, self.until)

    @callback
    def _resume(self, now: datetime):
        self._expiry = None
        self.until = None
        self.save()

    async def set_switch(self, key: str, value: bool):
        if key == "auto_connect":
            self.enabled = value
        else:
            if self._expiry:
                self._expiry()
                self._expiry = None
            self.until = dt_util.utcnow() + timedelta(minutes=self.minutes) if value else None
            if self.until:
                self._schedule_resume()
        self.save()
        if not self.allowed:
            await self.disconnect()

    @callback
    def _offline(self, now):
        self._timeout = None
        self.online = False
        self._notify()

    async def poll(self, device):
        async with self._lock:
            # A queued Bluetooth poll may run after a pause has started.
            if not self.allowed:
                return SensorUpdate(title=None, devices={})
            update = await self.data.async_poll(device)
            if self.allowed and any(v.native_value is not None for v in update.entity_values.values()):
                self.last_seen = dt_util.utcnow()
                self.online = True
                if self._timeout:
                    self._timeout()
                self._timeout = async_call_later(self.hass, 120, self._offline)
                self._notify()
            return update

    async def disconnect(self):
        if self._timeout:
            self._timeout()
        self._offline(None)
        async with self._lock:
            await self.data.disconnect()

    async def close(self):
        self._closed = True
        if self._expiry:
            self._expiry()
        await self.disconnect()


class ConnectionEntity(Entity):
    """Attach controls to the same Bluetooth device as the readings."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, entry: ConfigEntry, key: str):
        self.connection = entry.runtime_data
        self._attr_translation_key = key
        self._attr_unique_id = f"{entry.unique_id}-{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={("bluetooth", entry.unique_id)}, name=entry.title
        )

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.connection.listeners.add(self.async_write_ha_state)
        self.async_on_remove(lambda: self.connection.listeners.discard(self.async_write_ha_state))
