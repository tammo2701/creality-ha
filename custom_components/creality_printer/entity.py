"""Basis-Entität für gemeinsame Geräte-Metadaten."""
from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_NAME
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_MODEL, DEFAULT_MODEL, DOMAIN, MANUFACTURER, NAME
from .coordinator import CrealityCoordinator


class CrealityPrinterEntity(CoordinatorEntity[CrealityCoordinator]):
    """Gemeinsame Basis für alle Creality 3D Printer Entitäten."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: CrealityCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._entry = entry
        device_name = entry.data.get(CONF_NAME, NAME)
        model = (entry.data.get(CONF_MODEL) or "").strip() or DEFAULT_MODEL
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=device_name,
            manufacturer=MANUFACTURER,
            model=model,
        )