"""Binary sensor platform for Swan Smart Kettle."""

from __future__ import annotations

import logging

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONNECTIVITY_MAP, DOMAIN, LOGGER_NAME
from .coordinator import SwanKettleCoordinator
from .entity import SwanKettleEntity

_LOGGER = logging.getLogger(LOGGER_NAME)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Swan Kettle binary sensors."""
    coordinator: SwanKettleCoordinator = hass.data[DOMAIN][config_entry.entry_id]
    async_add_entities(
        [
            SwanKettleOnlineBinarySensor(coordinator),
        ]
    )


class SwanKettleOnlineBinarySensor(SwanKettleEntity, BinarySensorEntity):
    """Online status binary sensor."""

    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_icon = "mdi:wifi"

    def __init__(self, coordinator: SwanKettleCoordinator) -> None:
        """Initialize the online status binary sensor."""
        super().__init__(coordinator, "online")
        self._attr_name = "Online"
        self._attr_unique_id = f"{coordinator.kettle_endpoint_id}_online"

    @property
    def is_on(self) -> bool | None:
        """Return True if the kettle is online."""
        connectivity = self.coordinator.data.get("connectivity")
        if connectivity is None:
            return None
        # Only treat explicit "OK" as online. "UNREACHABLE" means offline.
        # Any other value is treated as unknown.
        if connectivity == "OK":
            return True
        if connectivity == "UNREACHABLE":
            return False
        return None

    @property
    def available(self) -> bool:
        """Return True if connectivity data is available."""
        connectivity = self.coordinator.data.get("connectivity")
        return super().available and connectivity is not None