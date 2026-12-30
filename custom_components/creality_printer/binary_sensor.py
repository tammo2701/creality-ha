"""Binäre Sensoren für Creality 3D-Drucker."""
from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import CrealityCoordinator
from .entity import CrealityPrinterEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Richtet den Sensor für den Druckstatus ein."""
    coordinator: CrealityCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([CrealityPrinterRunningSensor(coordinator, entry)])


class CrealityPrinterRunningSensor(CrealityPrinterEntity, BinarySensorEntity):
    """Zeigt an, ob der Drucker gerade aktiv druckt."""

    entity_description = BinarySensorEntityDescription(
        key="running",
        name="Läuft",
        device_class=BinarySensorDeviceClass.RUNNING,
    )

    def __init__(
        self, coordinator: CrealityCoordinator, entry: ConfigEntry
    ) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_running"

    @property
    def is_on(self) -> bool:
        """Gibt an, ob momentan aktiv gedruckt wird."""
        return (
            self.coordinator.data is not None
            and self.coordinator.data.status == "printing"
        )
