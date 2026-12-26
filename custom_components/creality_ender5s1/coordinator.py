"""DataUpdateCoordinator für den Creality Ender-5 S1."""
from __future__ import annotations

from datetime import timedelta
import logging

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import CrealityApiError, CrealityPrinterClient, PrinterState
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


class CrealityCoordinator(DataUpdateCoordinator[PrinterState]):
    """Koordiniert regelmäßige Statusabfragen vom Drucker."""

    def __init__(
        self,
        hass: HomeAssistant,
        client: CrealityPrinterClient,
        scan_interval: int,
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{client.host}",
            update_interval=timedelta(seconds=scan_interval),
        )
        self.client = client

    async def _async_update_data(self) -> PrinterState:
        """Fragt den aktuellen Druckerstatus ab."""
        try:
            return await self.client.async_get_state()
        except CrealityApiError as err:
            raise UpdateFailed(f"Fehler beim Abrufen des Druckerstatus: {err}") from err