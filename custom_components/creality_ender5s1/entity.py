"""Basis-Entität für gemeinsame Geräte-Metadaten."""
from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_NAME
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MANUFACTURER, MODEL, NAME
from .coordinator import CrealityCoordinator


class CrealityEnder5S1Entity(CoordinatorEntity[CrealityCoordinator]):
    """Gemeinsame Basis für alle Creality Ender-5 S1 Entitäten."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: CrealityCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._entry = entry
        device_name = entry.data.get(CONF_NAME, NAME)
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=device_name,
            manufacturer=MANUFACTURER,
            model=MODEL,
        )