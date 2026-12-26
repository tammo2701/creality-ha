"""Konstanten für die Creality Ender-5 S1 Integration."""
from __future__ import annotations

from homeassistant.const import Platform

DOMAIN = "creality_ender5s1"
NAME = "Creality Ender-5 S1"
MANUFACTURER = "Creality"
MODEL = "Ender-5 S1"

PLATFORMS: list[Platform] = [
    Platform.BUTTON,
    Platform.SENSOR,
    Platform.CAMERA,
]

CONF_PROTOCOL = "protocol"
CONF_API_KEY = "api_key"
CONF_CAMERA_STREAM_URL = "camera_stream_url"
CONF_CAMERA_SNAPSHOT_URL = "camera_snapshot_url"
CONF_SCAN_INTERVAL = "scan_interval"

PROTOCOL_MOONRAKER = "moonraker"
PROTOCOL_CREALITY_WS = "creality_ws"

DEFAULT_PORT_MOONRAKER = 7125
DEFAULT_PORT_CREALITY_WS = 9999
DEFAULT_SCAN_INTERVAL = 10
MIN_SCAN_INTERVAL = 5
MAX_SCAN_INTERVAL = 300

DEFAULT_TIMEOUT = 10