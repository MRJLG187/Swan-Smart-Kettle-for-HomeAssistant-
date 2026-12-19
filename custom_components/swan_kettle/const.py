"""Constants for the Swan Smart Kettle integration."""

from typing import Final

DOMAIN: Final = "swan_kettle"
NAME: Final = "Swan Smart Kettle"
MANUFACTURER: Final = "Swan Brand"
MODEL: Final = "A3M8SVUQCPXKFP"

# Default polling interval in seconds
DEFAULT_SCAN_INTERVAL: Final = 60

# Configuration
CONF_AMP_ENTRY_ID: Final = "amp_entry_id"
CONF_KETTLE_ENDPOINT_ID: Final = "kettle_endpoint_id"

# Alexa capability identifiers
CAPABILITY_POWER_CONTROLLER: Final = "Alexa.PowerController"
CAPABILITY_RANGE_CONTROLLER: Final = "Alexa.RangeController"
CAPABILITY_TOGGLE_CONTROLLER: Final = "Alexa.ToggleController"
CAPABILITY_MODE_CONTROLLER: Final = "Alexa.ModeController"
CAPABILITY_ENDPOINT_HEALTH: Final = "Alexa.EndpointHealth"
CAPABILITY_INVENTORY_LEVEL_SENSOR: Final = "Alexa.InventoryLevelSensor"

# Kettle-specific instance IDs (from device discovery)
INSTANCE_WATER_TEMPERATURE: Final = "11"
INSTANCE_DESCALE_COUNTDOWN: Final = "17"
INSTANCE_KEEP_WARM: Final = "14"
INSTANCE_SWAN_TOGGLE: Final = "15"
INSTANCE_DESCALE_RESET: Final = "16"
INSTANCE_OPERATING_STATUS: Final = "12"
INSTANCE_TEMPERATURE_PRESET: Final = "13"
INSTANCE_DESCALER_LEVEL: Final = "18"

# Property names
PROP_POWER_STATE: Final = "powerState"
PROP_RANGE_VALUE: Final = "rangeValue"
PROP_TOGGLE_STATE: Final = "toggleState"
PROP_MODE: Final = "mode"
PROP_CONNECTIVITY: Final = "connectivity"
PROP_LEVEL: Final = "level"

# Operating status modes
OPERATING_STATUS_MAP: Final = {
    "1": "Off",
    "2": "Heating",
    "3": "Keeping Warm",
    "4": "Low on Water",
}

# Temperature preset modes
TEMPERATURE_PRESET_MAP: Final = {
    "1": "40°C",
    "2": "60°C",
    "3": "80°C",
    "4": "85°C",
    "5": "90°C",
    "6": "100°C / Boil",
}

# Toggle states
TOGGLE_STATE_MAP: Final = {
    "ON": "on",
    "OFF": "off",
}

# Connectivity states
CONNECTIVITY_MAP: Final = {
    "OK": "online",
    "UNREACHABLE": "offline",
}

# Unit of measurement
UNIT_CELSIUS: Final = "°C"
UNIT_NONE: Final = ""

# Entity platform keys
PLATFORM_SENSOR: Final = "sensor"
PLATFORM_BINARY_SENSOR: Final = "binary_sensor"
PLATFORM_SWITCH: Final = "switch"

# Logging
LOGGER_NAME: Final = "custom_components.swan_kettle"