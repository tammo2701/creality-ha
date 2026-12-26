"""Kamera-Entität für Creality 3D-Drucker."""
from __future__ import annotations

import asyncio
import logging

import aiohttp
from aiohttp import web

from homeassistant.components.camera import Camera, CameraEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    CONF_CAMERA_SNAPSHOT_URL,
    CONF_CAMERA_STREAM_URL,
    CONF_MODEL,
    DEFAULT_MODEL,
    DEFAULT_TIMEOUT,
    DOMAIN,
    MANUFACTURER,
    NAME,
)

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Richtet die Kamera-Entität ein (sofern URL angegeben oder Standard angenommen)."""
    stream_url = (
        entry.options.get(CONF_CAMERA_STREAM_URL)
        or entry.data.get(CONF_CAMERA_STREAM_URL)
        or ""
    ).strip()
    snapshot_url = (
        entry.options.get(CONF_CAMERA_SNAPSHOT_URL)
        or entry.data.get(CONF_CAMERA_SNAPSHOT_URL)
        or ""
    ).strip()

    # Wenn keine URLs hinterlegt wurden, sinnvollen Standard für Sonic Pad / OctoPrint vorschlagen
    host = entry.data[CONF_HOST]
    if not stream_url and not snapshot_url:
        stream_url = f"http://{host}:8080/?action=stream"
        snapshot_url = f"http://{host}:8080/?action=snapshot"

    async_add_entities(
        [
            CrealityCamera(
                hass=hass,
                entry=entry,
                stream_url=stream_url or None,
                snapshot_url=snapshot_url or None,
            )
        ]
    )


class CrealityCamera(Camera):
    """Live-Kamera für den Creality Ender-5 S1 (MJPEG, Snapshot oder RTSP)."""

    _attr_has_entity_name = True
    _attr_name = "Kamera"
    _attr_icon = "mdi:webcam"

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        stream_url: str | None,
        snapshot_url: str | None,
    ) -> None:
        super().__init__()
        self._hass = hass
        self._entry = entry
        self._stream_url = stream_url
        self._snapshot_url = snapshot_url
        self._attr_unique_id = f"{entry.entry_id}_camera"

        device_name = entry.data.get(CONF_NAME, NAME)
        model = (entry.data.get(CONF_MODEL) or "").strip() or DEFAULT_MODEL
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=device_name,
            manufacturer=MANUFACTURER,
            model=model,
        )

        # RTSP/HLS-Streams können über HA Stream-Komponente wiedergegeben werden
        if self._stream_url and self._stream_url.lower().startswith(
            ("rtsp://", "rtsps://", "rtmp://")
        ):
            self._attr_supported_features = CameraEntityFeature.STREAM

    async def stream_source(self) -> str | None:
        """Gibt RTSP/RTMP Stream-URLs für Home Assistant zurück."""
        if self._stream_url and self._stream_url.lower().startswith(
            ("rtsp://", "rtsps://", "rtmp://")
        ):
            return self._stream_url
        return None

    async def async_camera_image(
        self, width: int | None = None, height: int | None = None
    ) -> bytes | None:
        """Lädt ein aktuelles Snapshot-Bild der Kamera."""
        if not self._snapshot_url:
            return None

        session = async_get_clientsession(self._hass)
        try:
            async with session.get(
                self._snapshot_url,
                timeout=aiohttp.ClientTimeout(total=DEFAULT_TIMEOUT),
            ) as response:
                if response.status != 200:
                    _LOGGER.warning(
                        "Kamera-Snapshot HTTP %s von %s",
                        response.status,
                        self._snapshot_url,
                    )
                    return None
                return await response.read()
        except (aiohttp.ClientError, asyncio.TimeoutError) as err:
            _LOGGER.debug("Fehler beim Abrufen des Kamera-Snapshots: %s", err)
            return None

    async def handle_async_mjpeg_stream(
        self, request: web.Request
    ) -> web.StreamResponse | None:
        """Leitet einen MJPEG-HTTP-Stream an das Home Assistant Dashboard weiter."""
        if not self._stream_url or not self._stream_url.lower().startswith(
            ("http://", "https://")
        ):
            return await super().handle_async_mjpeg_stream(request)

        session = async_get_clientsession(self._hass)
        try:
            async with session.get(
                self._stream_url,
                timeout=aiohttp.ClientTimeout(total=None, sock_connect=DEFAULT_TIMEOUT),
            ) as upstream:
                if upstream.status != 200:
                    _LOGGER.warning(
                        "Kamera-Stream HTTP %s von %s",
                        upstream.status,
                        self._stream_url,
                    )
                    return None

                response = web.StreamResponse(
                    status=200,
                    headers={
                        "Content-Type": upstream.headers.get(
                            "Content-Type",
                            "multipart/x-mixed-replace; boundary=frame",
                        )
                    },
                )
                await response.prepare(request)
                async for chunk in upstream.content.iter_chunked(16384):
                    await response.write(chunk)
                return response
        except (aiohttp.ClientError, asyncio.TimeoutError, ConnectionResetError) as err:
            _LOGGER.debug("Kamera-Stream beendet/fehlgeschlagen: %s", err)
            return None