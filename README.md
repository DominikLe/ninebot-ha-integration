# Ninebot Scooter integration for Home Assistant

> **This is a fork** of [ownbee/ninebot-integration](https://github.com/ownbee/ninebot-integration), maintained here with bug fixes,
> CI validation, and packaging improvements. See the [Changelog](#changelog) below for what changed
> compared to upstream.
>
> **AI disclosure:** Changes in this fork (fixes, tests, CI, packaging, this README) were made with
> AI assistance (Claude). Fixes were verified against a real Home Assistant instance and a physical
> scooter where noted in the changelog; review the code yourself before relying on it.

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=DominikLe&repository=ninebot-ha-integration&category=integration)

**NOTE: This integration is in an alpha state. Feel free to fork or help pushing PRs improving this integration.**

It connects and polls data from a Ninebot Scooter using BLE.

## Installation

### HACS

Click the badge above, or add this repository as a custom repository in HACS
manually (category: Integration), then install "Ninebot Scooter" from HACS.

### Manual

1. Copy the directory `custom_components/ninebot_scooter` into you installation under
   `<config_dir>/custom_components`.

2. Restart home assistant.

## Connection controls

For a phone app or firmware update, set **Pause duration** (1–1440 minutes,
default 30) and turn on **Pause connection**. Allow any current read to
finish and the Bluetooth connection to close before connecting the phone.
Choose enough time for the entire update. Turn the pause off to end it early.
Changing the duration affects the next pause. The current deadline is stored
in the switch's `pause_until` attribute and survives a restart.

Turn off **Auto-connect** to keep Home Assistant disconnected indefinitely.
This setting survives restarts and takes priority when a pause expires.
When enabled again, polling resumes on the next suitable Bluetooth advertisement.
Passive discovery remains active.

**Online** means a read returned data within the last two minutes and the
connection has not been paused or disabled. **Last seen** records the last
successful read. Home Assistant restores saved readings after restart, so
check the timestamp before using them in automations.

## Changelog

### 0.0.4

- Added per-scooter auto-connect and timed pauses for using the phone app.
  Settings and active pauses survive Home Assistant restarts.
- Added Online and Last seen entities with German and English labels.
- Keep the last reading when a sensor returns an empty value and restore
  saved readings through Home Assistant's Bluetooth processor.

### 0.0.3

- Fixed the Bluetooth-discovery confirmation dialog rendering with an empty body
  (no `strings.json`/`translations` shipped with the integration at all).
- Added a CI pipeline (hassfest, HACS validation, unit tests) that runs on every
  push/PR and daily.
- Added unit tests for the pure conversion logic (`device.py`, `sensor.py`) so
  regressions like the 0.0.2 setup bug get caught automatically.
- Added a `documentation`/`issue_tracker` link and sorted keys in `manifest.json`
  (required by hassfest).
- Added `LICENSE` (MIT) and repository topics (required for HACS validation).
- Added an original brand icon (`custom_components/ninebot_scooter/brand/`).
- Repository is now public so HACS custom-repository installs work without a
  personal access token.

### 0.0.2

- Fixed `NinebotBluetoothSensorEntity` failing to set up on current Home Assistant
  core versions: `PassiveBluetoothDataProcessor` now takes two type parameters
  (`_T`, `_DataT`), and this integration only supplied one. This was likely the
  root cause behind "Error setting up entry" reports. Fixed with the correct
  second type argument (`SensorUpdate`) instead of the placeholder `1` used in a
  community fork's workaround.
- Removed an unused, dead import in `__init__.py`.
- Bumped `ninebot-ble` to `0.0.6` (latest release).
- Added `hacs.json` so the repository validates correctly for HACS custom
  repository installs.
