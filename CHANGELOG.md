# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0-dev.4] - 2026-12-19

### Removed
- Removed Descaler Level sensor (`sensor.swan_kettle_descaler_level`) - Alexa does not expose usable InventoryLevelSensor data for this kettle. The entity permanently displayed Unavailable and provided no useful information.
- Removed Online binary sensor (`binary_sensor.swan_kettle_online`) due to unreliable Alexa EndpointHealth connectivity reporting. The sensor was unreliable as Alexa consistently reported UNREACHABLE despite successful communication.

### Changed
- Updated version to 1.0.0-dev.4

## [1.0.0-dev.3] - 2026-12-19

### Removed
- Removed Descaler Level sensor (`sensor.swan_kettle_descaler_level`) - Alexa does not expose usable InventoryLevelSensor data for this kettle. The entity permanently displayed Unavailable and provided no useful information.
- Removed Online binary sensor (`binary_sensor.swan_kettle_online`) due to unreliable Alexa EndpointHealth connectivity reporting. The sensor was unreliable as Alexa consistently reported UNREACHABLE despite successful communication.

### Changed
- Updated version to 1.0.0-dev.3

## [1.0.0-dev.2] - 2026-12-19

### Removed
- Removed Online binary sensor (`binary_sensor.swan_kettle_online`) due to unreliable Alexa EndpointHealth connectivity reporting. The sensor was unreliable as Alexa consistently reported UNREACHABLE despite successful communication.

### Changed
- Updated version to 1.0.0-dev.2

## [1.0.0-dev.1] - 2026-12-19

### Added
- Initial release of Swan Smart Kettle integration for Home Assistant
- **Phase 1**: Power ON/OFF control via Alexa PowerController (`switch.swan_kettle_power`)
- **Phase 2**: Temperature preset selection via ModeController instance 13 (`select.swan_kettle_temperature_preset`)
- **Phase 3**: Keep Warm ON/OFF control via ToggleController instance 14 (`switch.swan_kettle_keep_warm`)
- Read-only monitoring sensors:
  - Water temperature sensor (`sensor.swan_kettle_water_temperature`)
  - Operating status sensor (`sensor.swan_kettle_status`)
  - Temperature preset sensor (`sensor.swan_kettle_temperature_preset`)
  - Descale countdown sensor (`sensor.swan_kettle_descale_countdown`)
  - Online status binary sensor (`binary_sensor.swan_kettle_online`)
  - Descaler level sensor (`sensor.swan_kettle_descaler_level`)
- Authentication via existing Alexa Media Player integration
- Configuration flow with automatic kettle discovery
- Support for temperature presets: 40°C, 60°C, 80°C, 85°C, 90°C, 100°C/Boil
- Keep Warm function control via ToggleController instance 14
- Power ON/OFF control via PowerController
- Temperature preset selection via ModeController instance 13 (6 presets: 40°C, 60°C, 80°C, 85°C, 90°C, 100°C/Boil)
- Keep Warm control via ToggleController instance 14
- Descale countdown sensor (unitless 0-500, unit unknown)
- Operating status sensor (Off/Heating/Keeping Warm/Low on Water)
- Water temperature sensor (°C)
- Descale countdown sensor (unitless 0-500)
- Descaler level sensor (if available)
- Online status binary sensor (with improved UNREACHABLE handling)

### Changed
- Online binary sensor now correctly handles UNREACHABLE state (shows "Offline" instead of "Unknown")

### Security
- Reuses existing Alexa Media Player authentication - no separate Amazon credentials
- No Amazon credentials, cookies, or tokens stored by this integration

### Known Limitations
- Descale countdown unit unknown (reported as unitless 0-500)
- Descaler level sensor may not provide meaningful data
- Temperature preset selection may start kettle heating (observed physical behavior)
- Online status unreliable - Alexa reports UNREACHABLE despite successful communication
- Descaler Level sensor may not provide meaningful data
- Descale Reset (ToggleController instance 16) NOT implemented - purpose and physical behaviour unverified
- No local control - requires internet for Alexa cloud API
- Requires Alexa Media Player integration

### Safety Notes
- Temperature preset selection may start kettle heating (observed physical behavior)
- Power control directly operates the kettle's heating element
- Keep Warm function operates independently of power and temperature preset
- Descale Reset (ToggleController instance 16) NOT implemented - purpose and physical behaviour unverified
- Online status unreliable - Alexa reports UNREACHABLE despite successful communication