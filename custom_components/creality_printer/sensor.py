"""Sensoren für Creality 3D-Drucker (Status, Restzeit, Fortschritt, Temperaturen)."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, UnitOfTemperature, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .api import PrinterState
from .const import DOMAIN
from .coordinator import CrealityCoordinator
from .entity import CrealityPrinterEntity


def _format_duration(seconds: int | None) -> str | None:
    if seconds is None:
        return None
    seconds = max(0, int(seconds))
    hours, rem = divmod(seconds, 3600)
    minutes, secs = divmod(rem, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


@dataclass(frozen=True, kw_only=True)
class CrealitySensorDescription(SensorEntityDescription):
    """Beschreibung eines Drucker-Sensors."""

    value_fn: Callable[[PrinterState], Any]
    extra_attrs_fn: Callable[[PrinterState], dict[str, Any]] | None = None


SENSOR_DESCRIPTIONS: tuple[CrealitySensorDescription, ...] = (
    CrealitySensorDescription(
        key="status",
        name="Druckstatus",
        icon="mdi:printer-3d",
        device_class=SensorDeviceClass.ENUM,
        options=[
            "offline",
            "idle",
            "printing",
            "paused",
            "complete",
            "error",
            "unknown",
        ],
        value_fn=lambda state: state.status,
    ),
    CrealitySensorDescription(
        key="remaining_time",
        name="Verbleibende Zeit",
        icon="mdi:timer-sand",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        suggested_unit_of_measurement=UnitOfTime.MINUTES,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda state: state.remaining_seconds,
        extra_attrs_fn=lambda state: {
            "formatiert": _format_duration(state.remaining_seconds),
            "vergangene_zeit": _format_duration(state.elapsed_seconds),
        },
    ),
    CrealitySensorDescription(
        key="remaining_time_formatted",
        name="Restzeit (HH:MM:SS)",
        icon="mdi:clock-outline",
        value_fn=lambda state: _format_duration(state.remaining_seconds),
    ),
    CrealitySensorDescription(
        key="eta",
        name="Geschätztes Ende",
        icon="mdi:clock-check-outline",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=lambda state: state.eta,
    ),
    CrealitySensorDescription(
        key="progress",
        name="Fortschritt",
        icon="mdi:progress-clock",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda state: state.progress,
    ),
    CrealitySensorDescription(
        key="filename",
        name="Aktuelle Datei",
        icon="mdi:file-cad-box",
        value_fn=lambda state: state.filename,
    ),
    CrealitySensorDescription(
        key="nozzle_temp",
        name="Düsentemperatur",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda state: state.nozzle_temp,
        extra_attrs_fn=lambda state: {"zieltemperatur": state.nozzle_target},
    ),
    CrealitySensorDescription(
        key="bed_temp",
        name="Betttemperatur",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda state: state.bed_temp,
        extra_attrs_fn=lambda state: {"zieltemperatur": state.bed_target},
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Richtet die Drucker-Sensoren ein."""
    coordinator: CrealityCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        CrealityPrinterSensor(coordinator, entry, description)
        for description in SENSOR_DESCRIPTIONS
    )


class CrealityPrinterSensor(CrealityPrinterEntity, SensorEntity):
    """Sensor-Entität für Creality 3D-Drucker."""

    entity_description: CrealitySensorDescription

    def __init__(
        self,
        coordinator: CrealityCoordinator,
        entry: ConfigEntry,
        description: CrealitySensorDescription,
    ) -> None:
        super().__init__(coordinator, entry)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"

    @property
    def native_value(self) -> Any | datetime | None:
        if self.coordinator.data is None:
            return None
        return self.entity_description.value_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        if self.coordinator.data is None or self.entity_description.extra_attrs_fn is None:
            return None
        return self.entity_description.extra_attrs_fn(self.coordinator.data)