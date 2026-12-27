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
from homeassistant.helpers.service_info.dhcp import DhcpServiceInfo
from homeassistant.helpers.service_info.zeroconf import ZeroconfServiceInfo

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
    PROTOCOL_MOONRAKER: "Moonraker / Klipper (z. B. Sonic Pad, Nebula Pad, K1/K2)",
    PROTOCOL_CREALITY_WS: "Creality Wi-Fi / WebSocket (Port 9999)",
}


def _default_port_for_protocol(protocol: str) -> int:
    if protocol == PROTOCOL_CREALITY_WS:
        return DEFAULT_PORT_CREALITY_WS
    return DEFAULT_PORT_MOONRAKER


def _clean_discovered_name(raw_name: str | None) -> str:
    """Bereinigt mDNS-/DHCP-Hostnamen zu einem lesbaren Druckernamen."""
    if not raw_name:
        return NAME
    cleaned = raw_name.strip().rstrip(".")
    for suffix in ("._moonraker._tcp.local", "._http._tcp.local", ".local"):
        if cleaned.lower().endswith(suffix):
            cleaned = cleaned[: -len(suffix)]
    cleaned = cleaned.replace("-", " ").replace("_", " ").strip()
    if not cleaned:
        return NAME
    return cleaned.title() if cleaned.islower() else cleaned


class CrealityPrinterConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Konfigurationsassistent für universelle Creality 3D-Drucker."""

    VERSION = 1

    def __init__(self) -> None:
        self._discovered_host: str | None = None
        self._discovered_port: int = DEFAULT_PORT_MOONRAKER
        self._discovered_protocol: str = PROTOCOL_MOONRAKER
        self._discovered_name: str = NAME
        self._discovered_model: str = DEFAULT_MODEL

    async def _async_probe_printer(
        self, host: str, preferred_port: int | None = None
    ) -> tuple[str, int] | None:
        """Prüft lokal, ob unter host Moonraker oder Creality WebSocket erreichbar ist."""
        session = async_get_clientsession(self.hass)
        candidates: list[tuple[str, int]] = []
        if preferred_port == DEFAULT_PORT_CREALITY_WS:
            candidates.append((PROTOCOL_CREALITY_WS, DEFAULT_PORT_CREALITY_WS))
            candidates.append((PROTOCOL_MOONRAKER, DEFAULT_PORT_MOONRAKER))
        elif preferred_port and preferred_port not in (80, 443):
            candidates.append((PROTOCOL_MOONRAKER, preferred_port))
            if preferred_port != DEFAULT_PORT_MOONRAKER:
                candidates.append((PROTOCOL_MOONRAKER, DEFAULT_PORT_MOONRAKER))
            candidates.append((PROTOCOL_CREALITY_WS, DEFAULT_PORT_CREALITY_WS))
        else:
            candidates.append((PROTOCOL_MOONRAKER, DEFAULT_PORT_MOONRAKER))
            candidates.append((PROTOCOL_CREALITY_WS, DEFAULT_PORT_CREALITY_WS))

        seen: set[tuple[str, int]] = set()
        for protocol, port in candidates:
            if (protocol, port) in seen:
                continue
            seen.add((protocol, port))
            client = CrealityPrinterClient(
                session=session,
                host=host,
                port=port,
                protocol=protocol,
            )
            try:
                await client.async_test_connection()
                return protocol, port
            except (CrealityConnectionError, CrealityApiError):
                continue
            except Exception:  # pylint: disable=broad-except
                _LOGGER.debug(
                    "Fehler beim Prüfen von %s:%s (%s)", host, port, protocol
                )
        return None

    async def async_step_zeroconf(
        self, discovery_info: ZeroconfServiceInfo
    ) -> FlowResult:
        """Automatische Erkennung über mDNS / Zeroconf im lokalen Netzwerk."""
        host = discovery_info.host
        if not host:
            return self.async_abort(reason="no_host")

        # Bereits über dieselbe IP konfiguriert?
        for entry in self._async_current_entries():
            if entry.data.get(CONF_HOST) == host:
                return self.async_abort(reason="already_configured")

        probe = await self._async_probe_printer(host, discovery_info.port)
        if probe is None:
            return self.async_abort(reason="not_supported_device")

        protocol, port = probe
        unique_id = f"{protocol}_{host}_{port}"
        await self.async_set_unique_id(unique_id)
        self._abort_if_unique_id_configured(updates={CONF_HOST: host})

        self._discovered_host = host
        self._discovered_port = port
        self._discovered_protocol = protocol
        self._discovered_name = _clean_discovered_name(
            discovery_info.hostname or discovery_info.name
        )
        self._discovered_model = DEFAULT_MODEL
        self.context["title_placeholders"] = {"name": self._discovered_name}
        return await self.async_step_confirm()

    async def async_step_dhcp(
        self, discovery_info: DhcpServiceInfo
    ) -> FlowResult:
        """Automatische Erkennung über DHCP-Hostnamen im lokalen Netzwerk."""
        host = discovery_info.ip
        if not host:
            return self.async_abort(reason="no_host")

        for entry in self._async_current_entries():
            if entry.data.get(CONF_HOST) == host:
                return self.async_abort(reason="already_configured")

        probe = await self._async_probe_printer(host)
        if probe is None:
            return self.async_abort(reason="not_supported_device")

        protocol, port = probe
        unique_id = f"{protocol}_{host}_{port}"
        await self.async_set_unique_id(unique_id)
        self._abort_if_unique_id_configured(updates={CONF_HOST: host})

        self._discovered_host = host
        self._discovered_port = port
        self._discovered_protocol = protocol
        self._discovered_name = _clean_discovered_name(discovery_info.hostname)
        self._discovered_model = DEFAULT_MODEL
        self.context["title_placeholders"] = {"name": self._discovered_name}
        return await self.async_step_confirm()

    async def async_step_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Bestätigungsschritt für automatisch erkannte Creality-Drucker."""
        errors: dict[str, str] = {}
        host = self._discovered_host or ""
        protocol = self._discovered_protocol
        port = self._discovered_port

        if user_input is not None:
            protocol = user_input.get(CONF_PROTOCOL, protocol)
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
                    CONF_NAME: (user_input.get(CONF_NAME) or self._discovered_name).strip()
                    or NAME,
                    CONF_MODEL: (user_input.get(CONF_MODEL) or DEFAULT_MODEL).strip()
                    or DEFAULT_MODEL,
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
                vol.Required(CONF_NAME, default=self._discovered_name): str,
                vol.Optional(CONF_MODEL, default=self._discovered_model): str,
                vol.Required(CONF_PROTOCOL, default=protocol): vol.In(PROTOCOL_OPTIONS),
                vol.Optional(CONF_PORT, default=port): vol.Coerce(int),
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
            step_id="confirm",
            data_schema=schema,
            errors=errors,
            description_placeholders={
                "name": self._discovered_name,
                "host": host,
                "port": str(port),
            },
        )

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
                    CONF_MODEL: (user_input.get(CONF_MODEL) or DEFAULT_MODEL).strip()
                    or DEFAULT_MODEL,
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