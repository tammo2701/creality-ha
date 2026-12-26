"""Buttons für den Creality Ender-5 S1 (Start, Pause, Stop)."""
from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .api import CrealityApiError, CrealityPrinterClient
from .const import DOMAIN
from .coordinator import CrealityCoordinator
from .entity import CrealityEnder5S1Entity


@dataclass(frozen=True, kw_only=True)
class CrealityButtonDescription(ButtonEntityDescription):
    """Beschreibung eines Drucker-Buttons."""

    press_action: Callable[[CrealityPrinterClient], Awaitable[None]]


BUTTON_DESCRIPTIONS: tuple[CrealityButtonDescription, ...] = (
    CrealityButtonDescription(
        key="start_print",
        name="Druck starten",
        icon="mdi:play",
        press_action=lambda client: client.async_start_print(),
    ),
    CrealityButtonDescription(
        key="pause_print",
        name="Druck pausieren",
        icon="mdi:pause",
        press_action=lambda client: client.async_pause_print(),
    ),
    CrealityButtonDescription(
        key="stop_print",
        name="Druck stoppen",
        icon="mdi:stop",
        press_action=lambda client: client.async_stop_print(),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Richtet die Start/Pause/Stop-Buttons ein."""
    coordinator: CrealityCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        CrealityPrintButton(coordinator, entry, description)
        for description in BUTTON_DESCRIPTIONS
    )


class CrealityPrintButton(CrealityEnder5S1Entity, ButtonEntity):
    """Button zur Steuerung eines Druckauftrags."""

    entity_description: CrealityButtonDescription

    def __init__(
        self,
        coordinator: CrealityCoordinator,
        entry: ConfigEntry,
        description: CrealityButtonDescription,
    ) -> None:
        super().__init__(coordinator, entry)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"

    async def async_press(self) -> None:
        """Führt die Aktion auf dem Drucker aus und aktualisiert die Sensoren."""
        try:
            await self.entity_description.press_action(self.coordinator.client)
        except CrealityApiError as err:
            raise HomeAssistantError(
                f"Aktion '{self.entity_description.name}' fehlgeschlagen: {err}"
            ) from err
        await self.coordinator.async_request_refresh()