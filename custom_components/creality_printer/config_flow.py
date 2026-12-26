"""Config Flow für die Creality 3D Printer Integration."""
from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_NAME, CONF_PORT
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import CrealityApiError, CrealityConnectionError, CrealityPrinterClient
from .const import (
    CONF_API_KEY,
    CONF_CAMERA_SNAPSHOT_URL,
    CONF_CAMERA_STREAM_URL,
    CONF_MODEL,
    CONF_PROTOCOL,
    CONF_SCAN_INTERVAL,
    DEFAULT_MODEL,
    DEFAULT_PORT_CREALITY_WS,
    DEFAULT_PORT_MOONRAKER,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
    NAME,
    PROTOCOL_CREALITY_WS,
    PROTOCOL_MOONRAKER,
)

_LOGGER = logging.getLogger(__name__)

PROTOCOL_OPTIONS = {
    PROTOCOL_MOONRAKER: "Moonraker / Klipper (z. B. Sonic Pad, Nebula Pad)",
    PROTOCOL_CREALITY_WS: "Creality Wi-Fi Box (WebSocket Port 9999)",
}


def _default_port_for_protocol(protocol: str) -> int:
    if protocol == PROTOCOL_CREALITY_WS:
        return DEFAULT_PORT_CREALITY_WS
    return DEFAULT_PORT_MOONRAKER


class CrealityPrinterConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Konfigurationsassistent für den Creality Ender-5 S1."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            protocol = user_input[CONF_PROTOCOL]
            host = user_input[CONF_HOST].strip()
            port = int(user_input.get(CONF_PORT) or _default_port_for_protocol(protocol))
            api_key = (user_input.get(CONF_API_KEY) or "").strip() or None

            session = async_get_clientsession(self.hass)
            client = CrealityPrinterClient(
                session=session,
                host=host,
                port=port,
                protocol=protocol,
                api_key=api_key,
            )

            try:
                await client.async_test_connection()
            except CrealityConnectionError:
                errors["base"] = "cannot_connect"
            except CrealityApiError:
                errors["base"] = "invalid_response"
            except Exception:  # pylint: disable=broad-except
                _LOGGER.exception("Unerwarteter Fehler beim Verbinden mit dem Drucker")
                errors["base"] = "unknown"
            else:
                unique_id = f"{protocol}_{host}_{port}"
                await self.async_set_unique_id(unique_id)
                self._abort_if_unique_id_configured()

                data = {
                    CONF_NAME: user_input.get(CONF_NAME, NAME).strip() or NAME,
                    CONF_MODEL: (user_input.get(CONF_MODEL) or DEFAULT_MODEL).strip() or DEFAULT_MODEL,
                    CONF_HOST: host,
                    CONF_PORT: port,
                    CONF_PROTOCOL: protocol,
                    CONF_API_KEY: api_key or "",
                    CONF_CAMERA_STREAM_URL: (
                        user_input.get(CONF_CAMERA_STREAM_URL) or ""
                    ).strip(),
                    CONF_CAMERA_SNAPSHOT_URL: (
                        user_input.get(CONF_CAMERA_SNAPSHOT_URL) or ""
                    ).strip(),
                    CONF_SCAN_INTERVAL: int(
                        user_input.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
                    ),
                }
                return self.async_create_entry(title=data[CONF_NAME], data=data)

        schema = vol.Schema(
            {
                vol.Required(CONF_NAME, default=NAME): str,
                vol.Optional(CONF_MODEL, default=DEFAULT_MODEL): str,
                vol.Required(CONF_PROTOCOL, default=PROTOCOL_MOONRAKER): vol.In(
                    PROTOCOL_OPTIONS
                ),
                vol.Required(CONF_HOST): str,
                vol.Optional(CONF_PORT, default=DEFAULT_PORT_MOONRAKER): vol.Coerce(int),
                vol.Optional(CONF_API_KEY, default=""): str,
                vol.Optional(CONF_CAMERA_STREAM_URL, default=""): str,
                vol.Optional(CONF_CAMERA_SNAPSHOT_URL, default=""): str,
                vol.Optional(
                    CONF_SCAN_INTERVAL, default=DEFAULT_SCAN_INTERVAL
                ): vol.All(
                    vol.Coerce(int),
                    vol.Range(min=MIN_SCAN_INTERVAL, max=MAX_SCAN_INTERVAL),
                ),
            }
        )

        return self.async_show_form(
            step_id="user", data_schema=schema, errors=errors
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> CrealityPrinterOptionsFlow:
        """Gibt den Options-Flow zurück."""
        return CrealityPrinterOptionsFlow(config_entry)


class CrealityPrinterOptionsFlow(config_entries.OptionsFlow):
    """Erlaubt das spätere Ändern von Kamera-URLs, API-Key und Abfrageintervall."""

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        self._entry = config_entry

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        if user_input is not None:
            return self.async_create_entry(
                title="",
                data={
                    CONF_API_KEY: (user_input.get(CONF_API_KEY) or "").strip(),
                    CONF_CAMERA_STREAM_URL: (
                        user_input.get(CONF_CAMERA_STREAM_URL) or ""
                    ).strip(),
                    CONF_CAMERA_SNAPSHOT_URL: (
                        user_input.get(CONF_CAMERA_SNAPSHOT_URL) or ""
                    ).strip(),
                    CONF_SCAN_INTERVAL: int(
                        user_input.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
                    ),
                },
            )

        current_api_key = self._entry.options.get(
            CONF_API_KEY, self._entry.data.get(CONF_API_KEY, "")
        )
        current_stream = self._entry.options.get(
            CONF_CAMERA_STREAM_URL, self._entry.data.get(CONF_CAMERA_STREAM_URL, "")
        )
        current_snapshot = self._entry.options.get(
            CONF_CAMERA_SNAPSHOT_URL,
            self._entry.data.get(CONF_CAMERA_SNAPSHOT_URL, ""),
        )
        current_interval = self._entry.options.get(
            CONF_SCAN_INTERVAL,
            self._entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
        )

        schema = vol.Schema(
            {
                vol.Optional(CONF_API_KEY, default=current_api_key): str,
                vol.Optional(CONF_CAMERA_STREAM_URL, default=current_stream): str,
                vol.Optional(CONF_CAMERA_SNAPSHOT_URL, default=current_snapshot): str,
                vol.Optional(
                    CONF_SCAN_INTERVAL, default=current_interval
                ): vol.All(
                    vol.Coerce(int),
                    vol.Range(min=MIN_SCAN_INTERVAL, max=MAX_SCAN_INTERVAL),
                ),
            }
        )

        return self.async_show_form(step_id="init", data_schema=schema)