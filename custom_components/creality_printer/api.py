"""API-Client für Creality 3D-Drucker (Moonraker/Klipper & Creality WebSocket)."""
from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import json
import logging
from typing import Any

import aiohttp

from .const import (
    DEFAULT_TIMEOUT,
    PROTOCOL_CREALITY_WS,
    PROTOCOL_MOONRAKER,
)

_LOGGER = logging.getLogger(__name__)


class CrealityApiError(Exception):
    """Basisfehler für die Kommunikation mit dem Drucker."""


class CrealityConnectionError(CrealityApiError):
    """Fehler beim Verbindungsaufbau."""


@dataclass
class PrinterState:
    """Normalisierter Zustand des 3D-Druckers."""

    status: str = "offline"
    filename: str | None = None
    progress: float = 0.0
    elapsed_seconds: int = 0
    remaining_seconds: int | None = None
    eta: datetime | None = None
    nozzle_temp: float | None = None
    nozzle_target: float | None = None
    bed_temp: float | None = None
    bed_target: float | None = None
    raw: dict[str, Any] | None = None


def _normalize_status(raw_status: str | int | None) -> str:
    """Übersetzt unterschiedliche Statuswerte in einheitliche Bezeichner."""
    if raw_status is None:
        return "unknown"
    if isinstance(raw_status, int):
        # Creality WebSocket state codes
        mapping = {
            0: "idle",
            1: "printing",
            2: "complete",
            3: "error",
            4: "error",
            5: "paused",
        }
        return mapping.get(raw_status, "unknown")

    value = str(raw_status).strip().lower()
    if value in ("printing", "busy", "running", "in_progress", "in progress"):
        return "printing"
    if value in ("paused", "pausing"):
        return "paused"
    if value in ("complete", "completed", "finished", "done"):
        return "complete"
    if value in ("cancelled", "canceled", "stopped", "standby", "idle", "ready"):
        return "idle"
    if value in ("error", "failed", "shutdown"):
        return "error"
    return "unknown"


class CrealityPrinterClient:
    """Asynchroner Client für Moonraker/Klipper oder Creality WebSocket."""

    def __init__(
        self,
        session: aiohttp.ClientSession,
        host: str,
        port: int,
        protocol: str = PROTOCOL_MOONRAKER,
        api_key: str | None = None,
    ) -> None:
        self._session = session
        self._host = host.strip()
        self._port = int(port)
        self._protocol = protocol
        self._api_key = (api_key or "").strip() or None
        self._last_filename: str | None = None

    @property
    def host(self) -> str:
        return self._host

    @property
    def port(self) -> int:
        return self._port

    @property
    def protocol(self) -> str:
        return self._protocol

    def _moonraker_headers(self) -> dict[str, str]:
        headers: dict[str, str] = {}
        if self._api_key:
            headers["X-Api-Key"] = self._api_key
        return headers

    def _moonraker_url(self, path: str) -> str:
        return f"http://{self._host}:{self._port}{path}"

    def _ws_url(self) -> str:
        return f"ws://{self._host}:{self._port}/"

    async def async_test_connection(self) -> None:
        """Prüft, ob der Drucker erreichbar ist."""
        await self.async_get_state()

    async def async_get_state(self) -> PrinterState:
        """Liest den aktuellen Druckerstatus."""
        if self._protocol == PROTOCOL_CREALITY_WS:
            return await self._async_get_state_creality_ws()
        return await self._async_get_state_moonraker()

    async def _async_get_state_moonraker(self) -> PrinterState:
        url = self._moonraker_url(
            "/printer/objects/query"
            "?print_stats&display_status&virtual_sdcard&extruder&heater_bed"
        )
        try:
            async with self._session.get(
                url,
                headers=self._moonraker_headers(),
                timeout=aiohttp.ClientTimeout(total=DEFAULT_TIMEOUT),
            ) as response:
                if response.status != 200:
                    raise CrealityApiError(
                        f"Moonraker antwortete mit HTTP {response.status}"
                    )
                payload = await response.json()
        except (aiohttp.ClientError, asyncio.TimeoutError) as err:
            raise CrealityConnectionError(
                f"Keine Verbindung zu Moonraker ({self._host}:{self._port}): {err}"
            ) from err

        status_data = payload.get("result", {}).get("status", {})
        print_stats = status_data.get("print_stats", {})
        display_status = status_data.get("display_status", {})
        virtual_sdcard = status_data.get("virtual_sdcard", {})
        extruder = status_data.get("extruder", {})
        heater_bed = status_data.get("heater_bed", {})

        state_str = _normalize_status(print_stats.get("state"))
        filename = print_stats.get("filename") or None
        if filename:
            self._last_filename = filename

        raw_progress = display_status.get("progress")
        if raw_progress is None:
            raw_progress = virtual_sdcard.get("progress")
        progress_fraction = float(raw_progress or 0.0)
        progress_fraction = max(0.0, min(1.0, progress_fraction))
        progress_percent = round(progress_fraction * 100.0, 1)

        elapsed = int(float(print_stats.get("print_duration") or 0.0))
        remaining: int | None = None
        eta: datetime | None = None

        if state_str in ("printing", "paused") and progress_fraction > 0.01 and elapsed > 0:
            total_estimated = elapsed / progress_fraction
            remaining = max(0, int(round(total_estimated - elapsed)))
            eta = datetime.now(timezone.utc) + timedelta(seconds=remaining)
        elif state_str == "complete":
            remaining = 0

        return PrinterState(
            status=state_str,
            filename=filename,
            progress=progress_percent,
            elapsed_seconds=elapsed,
            remaining_seconds=remaining,
            eta=eta,
            nozzle_temp=_safe_round(extruder.get("temperature")),
            nozzle_target=_safe_round(extruder.get("target")),
            bed_temp=_safe_round(heater_bed.get("temperature")),
            bed_target=_safe_round(heater_bed.get("target")),
            raw=status_data,
        )

    async def _async_get_state_creality_ws(self) -> PrinterState:
        """Fragt den aktuellen Status über das Creality-WebSocket-Protokoll (Port 9999) ab."""
        try:
            async with self._session.ws_connect(
                self._ws_url(),
                heartbeat=10,
                timeout=aiohttp.ClientTimeout(total=DEFAULT_TIMEOUT),
            ) as ws:
                data: dict[str, Any] = {}
                # Warte auf Status-Nachrichten (bis zu 3 Frames, max. ~3s)
                for _ in range(3):
                    try:
                        msg = await asyncio.wait_for(ws.receive(), timeout=2.0)
                    except asyncio.TimeoutError:
                        break
                    if msg.type == aiohttp.WSMsgType.TEXT:
                        try:
                            parsed = json.loads(msg.data)
                        except json.JSONDecodeError:
                            continue
                        if isinstance(parsed, dict):
                            data.update(parsed)
                            if "state" in data or "printJobTime" in data or "nozzleTemp" in data:
                                break
                    elif msg.type in (aiohttp.WSMsgType.CLOSED, aiohttp.WSMsgType.ERROR):
                        break
        except (aiohttp.ClientError, asyncio.TimeoutError) as err:
            raise CrealityConnectionError(
                f"Keine Verbindung zum Creality WebSocket ({self._host}:{self._port}): {err}"
            ) from err

        state_str = _normalize_status(data.get("state"))
        filename = data.get("printFileName") or data.get("fileName") or None
        if filename:
            self._last_filename = filename

        progress = float(data.get("printProgress") or data.get("progress") or 0.0)
        progress = round(max(0.0, min(100.0, progress)), 1)

        elapsed = int(float(data.get("printJobTime") or 0))
        left_raw = data.get("printLeftTime")
        remaining: int | None = None
        eta: datetime | None = None

        if left_raw is not None:
            remaining = max(0, int(float(left_raw)))
            if state_str in ("printing", "paused") and remaining > 0:
                eta = datetime.now(timezone.utc) + timedelta(seconds=remaining)
        elif state_str in ("printing", "paused") and progress > 1.0 and elapsed > 0:
            total_estimated = elapsed / (progress / 100.0)
            remaining = max(0, int(round(total_estimated - elapsed)))
            eta = datetime.now(timezone.utc) + timedelta(seconds=remaining)
        elif state_str == "complete":
            remaining = 0

        return PrinterState(
            status=state_str,
            filename=filename,
            progress=progress,
            elapsed_seconds=elapsed,
            remaining_seconds=remaining,
            eta=eta,
            nozzle_temp=_safe_round(data.get("nozzleTemp")),
            nozzle_target=_safe_round(data.get("targetNozzleTemp")),
            bed_temp=_safe_round(data.get("bedTemp0") or data.get("bedTemp")),
            bed_target=_safe_round(data.get("targetBedTemp0") or data.get("targetBedTemp")),
            raw=data,
        )

    async def async_start_print(self, filename: str | None = None) -> None:
        """Startet oder setzt einen Druck fort."""
        target_file = filename or self._last_filename
        if self._protocol == PROTOCOL_CREALITY_WS:
            # Wenn pausiert -> fortsetzen, sonst Datei starten
            state = await self.async_get_state()
            if state.status == "paused":
                await self._async_send_creality_ws({"method": "set", "params": {"pause": 0}})
                return
            if not target_file:
                raise CrealityApiError("Keine G-Code-Datei zum Starten bekannt.")
            await self._async_send_creality_ws(
                {"method": "set", "params": {"opGcodeFile": f"prtstart:{target_file}"}}
            )
            return

        # Moonraker / Klipper
        state = await self.async_get_state()
        if state.status == "paused":
            await self._async_moonraker_post("/printer/print/resume")
            return

        if not target_file:
            target_file = await self._async_get_latest_moonraker_file()
        if not target_file:
            raise CrealityApiError("Keine G-Code-Datei zum Starten gefunden.")

        await self._async_moonraker_post(
            "/printer/print/start", params={"filename": target_file}
        )

    async def async_pause_print(self) -> None:
        """Pausiert den laufenden Druck."""
        if self._protocol == PROTOCOL_CREALITY_WS:
            await self._async_send_creality_ws({"method": "set", "params": {"pause": 1}})
            return
        await self._async_moonraker_post("/printer/print/pause")

    async def async_stop_print(self) -> None:
        """Bricht den laufenden Druck ab."""
        if self._protocol == PROTOCOL_CREALITY_WS:
            await self._async_send_creality_ws({"method": "set", "params": {"stop": 1}})
            return
        await self._async_moonraker_post("/printer/print/cancel")

    async def _async_get_latest_moonraker_file(self) -> str | None:
        url = self._moonraker_url("/server/files/list?root=gcodes")
        try:
            async with self._session.get(
                url,
                headers=self._moonraker_headers(),
                timeout=aiohttp.ClientTimeout(total=DEFAULT_TIMEOUT),
            ) as response:
                if response.status != 200:
                    return None
                payload = await response.json()
        except (aiohttp.ClientError, asyncio.TimeoutError):
            return None

        files = payload.get("result", [])
        if not files:
            return None
        files_sorted = sorted(
            files, key=lambda item: float(item.get("modified", 0)), reverse=True
        )
        return files_sorted[0].get("path")

    async def _async_moonraker_post(
        self, path: str, params: dict[str, Any] | None = None
    ) -> None:
        url = self._moonraker_url(path)
        try:
            async with self._session.post(
                url,
                params=params,
                headers=self._moonraker_headers(),
                timeout=aiohttp.ClientTimeout(total=DEFAULT_TIMEOUT),
            ) as response:
                if response.status not in (200, 201, 204):
                    text = await response.text()
                    raise CrealityApiError(
                        f"Moonraker-Befehl {path} fehlgeschlagen (HTTP {response.status}): {text}"
                    )
        except (aiohttp.ClientError, asyncio.TimeoutError) as err:
            raise CrealityConnectionError(
                f"Verbindungsfehler bei Moonraker-Befehl {path}: {err}"
            ) from err

    async def _async_send_creality_ws(self, payload: dict[str, Any]) -> None:
        try:
            async with self._session.ws_connect(
                self._ws_url(),
                timeout=aiohttp.ClientTimeout(total=DEFAULT_TIMEOUT),
            ) as ws:
                await ws.send_json(payload)
        except (aiohttp.ClientError, asyncio.TimeoutError) as err:
            raise CrealityConnectionError(
                f"Verbindungsfehler beim Senden an Creality WebSocket: {err}"
            ) from err


def _safe_round(value: Any, ndigits: int = 1) -> float | None:
    if value is None:
        return None
    try:
        return round(float(value), ndigits)
    except (TypeError, ValueError):
        return None