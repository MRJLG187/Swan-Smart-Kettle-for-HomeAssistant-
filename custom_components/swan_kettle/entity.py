"""Base entity for Swan Smart Kettle."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MANUFACTURER, MODEL, NAME
from .coordinator import SwanKettleCoordinator


class SwanKettleEntity(CoordinatorEntity[SwanKettleCoordinator]):
    """Base class for Swan Kettle entities."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: SwanKettleCoordinator,
        entity_suffix: str,
    ) -> None:
        """Initialize the entity."""
        super().__init__(coordinator)
        self._entity_suffix = entity_suffix

    @property
    def device_info(self) -> DeviceInfo:
        """Return device info for the kettle."""
        return DeviceInfo(
            identifiers={(DOMAIN, self.coordinator.kettle_endpoint_id)},
            manufacturer=MANUFACTURER,
            model=MODEL,
            name=NAME,
            configuration_url="https://alexa.amazon.co.uk",
        )

    @property
    def available(self) -> bool:
        """Return True if entity is available."""
        return (
            super().available
            and self.coordinator.data is not None
            and self.coordinator.last_update_success
        )