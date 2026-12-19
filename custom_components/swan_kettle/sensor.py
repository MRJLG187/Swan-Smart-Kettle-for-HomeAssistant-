"""Sensor platform for Swan Smart Kettle."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    CONNECTIVITY_MAP,
    DOMAIN,
    INSTANCE_DESCALE_COUNTDOWN,
    INSTANCE_DESCALE_RESET,
    INSTANCE_DESCALER_LEVEL,
    INSTANCE_KEEP_WARM,
    INSTANCE_OPERATING_STATUS,
    INSTANCE_SWAN_TOGGLE,
    INSTANCE_TEMPERATURE_PRESET,
    INSTANCE_WATER_TEMPERATURE,
    LOGGER_NAME,
    OPERATING_STATUS_MAP,
    TEMPERATURE_PRESET_MAP,
    TOGGLE_STATE_MAP,
    UNIT_CELSIUS,
    UNIT_NONE,
)
from .coordinator import SwanKettleCoordinator
from .entity import SwanKettleEntity

_LOGGER = logging.getLogger(LOGGER_NAME)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Swan Kettle sensors."""
    coordinator: SwanKettleCoordinator = hass.data[DOMAIN][config_entry.entry_id]
    async_add_entities(
        [
            SwanKettleWaterTemperatureSensor(coordinator),
            SwanKettleDescaleCountdownSensor(coordinator),
            SwanKettleOperatingStatusSensor(coordinator),
            SwanKettleTemperaturePresetSensor(coordinator),
            SwanKettleDescalerLevelSensor(coordinator),
        ]
    )


class SwanKettleWaterTemperatureSensor(SwanKettleEntity, SensorEntity):
    """Water temperature sensor."""

    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = "°C"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 1

    def __init__(self, coordinator: SwanKettleCoordinator) -> None:
        """Initialize the water temperature sensor."""
        super().__init__(coordinator, "water_temperature")
        self._attr_name = "Water Temperature"
        self._attr_unique_id = f"{coordinator.kettle_endpoint_id}_water_temperature"

    @property
    def native_value(self) -> float | None:
        """Return the current water temperature."""
        return self.coordinator.data.get("water_temperature")

    @property
    def available(self) -> bool:
        """Return True if water temperature data is available."""
        return (
            super().available
            and "water_temperature" in self.coordinator.data
            and self.coordinator.data["water_temperature"] is not None
        )


class SwanKettleDescaleCountdownSensor(SwanKettleEntity, SensorEntity):
    """Descale countdown sensor."""

    _attr_device_class = None
    _attr_native_unit_of_measurement = None
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:water-outline"

    def __init__(self, coordinator: SwanKettleCoordinator) -> None:
        """Initialize the descale countdown sensor."""
        super().__init__(coordinator, "descale_countdown")
        self._attr_name = "Descale Countdown"
        self._attr_unique_id = f"{coordinator.kettle_endpoint_id}_descale_countdown"

    @property
    def native_value(self) -> float | None:
        """Return the current descale countdown value."""
        return self.coordinator.data.get("descale_countdown")

    @property
    def available(self) -> bool:
        """Return True if descale countdown data is available."""
        return (
            super().available
            and "descale_countdown" in self.coordinator.data
            and self.coordinator.data["descale_countdown"] is not None
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return additional attributes."""
        return {
            "range_min": 0,
            "range_max": 500,
            "precision": 1,
            "unit_note": "Unit unknown (reported as unitless by device)",
        }


class SwanKettleOperatingStatusSensor(SwanKettleEntity, SensorEntity):
    """Operating status sensor."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = ["Off", "Heating", "Keeping Warm", "Low on Water"]
    _attr_icon = "mdi:kettle"

    def __init__(self, coordinator: SwanKettleCoordinator) -> None:
        """Initialize the operating status sensor."""
        super().__init__(coordinator, "operating_status")
        self._attr_name = "Operating Status"
        self._attr_unique_id = f"{coordinator.kettle_endpoint_id}_operating_status"

    @property
    def native_value(self) -> str | None:
        """Return the current operating status."""
        raw_value = self.coordinator.data.get("operating_status")
        if raw_value is None:
            return None
        return OPERATING_STATUS_MAP.get(str(raw_value), f"Unknown ({raw_value})")

    @property
    def available(self) -> bool:
        """Return True if operating status data is available."""
        return (
            super().available
            and "operating_status" in self.coordinator.data
            and self.coordinator.data["operating_status"] is not None
        )


class SwanKettleTemperaturePresetSensor(SwanKettleEntity, SensorEntity):
    """Temperature preset sensor (read-only in Phase 1)."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = ["40°C", "60°C", "80°C", "85°C", "90°C", "100°C / Boil"]
    _attr_icon = "mdi:thermometer"

    def __init__(self, coordinator: SwanKettleCoordinator) -> None:
        """Initialize the temperature preset sensor."""
        super().__init__(coordinator, "temperature_preset")
        self._attr_name = "Temperature Preset"
        self._attr_unique_id = f"{coordinator.kettle_endpoint_id}_temperature_preset"

    @property
    def native_value(self) -> str | None:
        """Return the current temperature preset."""
        raw_value = self.coordinator.data.get("temperature_preset")
        if raw_value is None:
            return None
        return TEMPERATURE_PRESET_MAP.get(str(raw_value), f"Unknown ({raw_value})")

    @property
    def available(self) -> bool:
        """Return True if temperature preset data is available."""
        return (
            super().available
            and "temperature_preset" in self.coordinator.data
            and self.coordinator.data["temperature_preset"] is not None
        )


class SwanKettleDescalerLevelSensor(SwanKettleEntity, SensorEntity):
    """Descaler level sensor."""

    _attr_device_class = None
    _attr_native_unit_of_measurement = None
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:flask-outline"

    def __init__(self, coordinator: SwanKettleCoordinator) -> None:
        """Initialize the descaler level sensor."""
        super().__init__(coordinator, "descaler_level")
        self._attr_name = "Descaler Level"
        self._attr_unique_id = f"{coordinator.kettle_endpoint_id}_descaler_level"

    @property
    def native_value(self) -> float | None:
        """Return the current descaler level."""
        return self.coordinator.data.get("descaler_level")

    @property
    def available(self) -> bool:
        """Return True if descaler level data is available."""
        return (
            super().available
            and "descaler_level" in self.coordinator.data
            and self.coordinator.data["descaler_level"] is not None
        )