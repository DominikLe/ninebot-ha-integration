from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

import pytest

from custom_components.ninebot_scooter.binary_sensor import Online
from custom_components.ninebot_scooter.connection import Connection
from custom_components.ninebot_scooter.number import PauseMinutes
from custom_components.ninebot_scooter.sensor import LastSeen
from custom_components.ninebot_scooter.switch import ConnectionSwitch


def setup_connection(options=None):
    entry = SimpleNamespace(options=options or {}, unique_id="test", title="Scooter")
    hass = Mock()
    hass.config_entries.async_update_entry.side_effect = lambda entry, options: setattr(entry, "options", options)
    entry.runtime_data = Connection(hass, entry, AsyncMock())
    return entry


@pytest.mark.asyncio
@patch("custom_components.ninebot_scooter.connection.async_track_point_in_utc_time")
async def test_pause_restart_and_permanent_off(timer):
    entry = setup_connection()
    duration = PauseMinutes(entry, "pause_minutes")
    await duration.async_set_native_value(15)
    pause = ConnectionSwitch(entry, "pause")
    await pause.async_turn_on()
    assert pause.is_on
    entry.runtime_data.data.disconnect.assert_awaited_once()
    restored = setup_connection(entry.options)
    conn = restored.runtime_data
    assert conn.minutes == 15
    assert conn.until == entry.runtime_data.until
    assert not conn.allowed
    await conn.poll(None)
    conn.data.async_poll.assert_not_awaited()
    auto = ConnectionSwitch(restored, "auto_connect")
    await auto.async_turn_off()
    timer.call_args.args[1](conn.until)
    assert conn.until is None
    assert not setup_connection(restored.options).runtime_data.allowed
    await auto.async_turn_on()
    assert conn.allowed


@pytest.mark.asyncio
@patch("custom_components.ninebot_scooter.connection.async_call_later")
async def test_online_timeout_preserves_timestamp(timer):
    entry = setup_connection()
    conn = entry.runtime_data
    online = Online(entry, "online")
    seen = LastSeen(entry, "last_seen")
    conn.data.async_poll.return_value.entity_values = {}
    await conn.poll(None)
    assert not online.is_on
    assert seen.native_value is None
    conn.data.async_poll.return_value.entity_values = {"test": SimpleNamespace(native_value=0)}
    await conn.poll(None)
    assert online.is_on
    timestamp = seen.native_value
    assert timestamp is not None
    timer.call_args.args[2](None)
    assert not online.is_on
    assert seen.native_value == timestamp
