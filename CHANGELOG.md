# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0-dev.1] - 2026-12-19

### Added - Phase 1: Read-Only Monitoring

#### Core Integration
- Initial integration structure for `swan_kettle` domain
- Alexa Media Player session reuse - no separate authentication
- Configuration flow with automatic kettle discovery
- DataUpdateCoordinator with 60-second polling interval
- Dual API support: GraphQL primary + legacy Phoenix fallback

#### Entities (Read-Only)
- **Water Temperature** (`sensor.swan_kettle_water_temperature`)
  - RangeController instance 11
  - Unit: °C, range 0-100°C, precision 1°C
- **Descale Countdown** (`sensor.swan_kettle_descale_countdown`)
  - RangeController instance 17
  - Unitless 0-500, precision 1 (unit unknown)
- **Operating Status** (`sensor.swan_kettle_status`)
  - ModeController instance 12
  - States: Off, Heating, Keeping Warm, Low on Water
- **Temperature Preset** (`sensor.swan_kettle_temperature_preset`)
  - ModeController instance 13
  - States: 40°C, 60°C, 80°C, 85°C, 90°C, 100°C / Boil
- **Descaler Level** (`sensor.swan_kettle_descaler_level`)
  - InventoryLevelSensor instance 18
  - Retrieved via legacy Phoenix API fallback
- **Online Status** (`binary_sensor.swan_kettle_online`)
  - EndpointHealth connectivity
  - States: Online / Offline

#### Technical Features
- Automatic discovery of Alexa Media Player integration
- Automatic discovery of Swan kettle devices (AAA_SonarCloudService_ prefix)
- Reuses existing AMP authenticated `AlexaLogin` session
- No separate Amazon authentication or cookie handling
- Graceful fallback to legacy Phoenix API for capabilities not in GraphQL query
- Proper error handling and cached data fallback on API failures
- Device registry entry with manufacturer/model info
- HACS-compatible repository structure

#### Documentation
- Comprehensive README with installation and troubleshooting
- CHANGELOG
- MIT License
- HACS metadata (hacs.json)
- Translations support (English)

### Security
- Strictly read-only - no write/control operations implemented
- No Amazon credentials stored or transmitted
- Reuses existing AMP authenticated session
- No cookie copying or separate authentication

### Known Limitations
- Descale countdown unit not specified by device (unitless 0-500)
- ModeController (status, preset) and InventoryLevelSensor may only appear via legacy API
- EndpointHealth connectivity dependent on Alexa API availability
- Requires internet connectivity for Alexa cloud API
- Phase 1 is strictly monitoring - no kettle controls

---

## [Unreleased] - Planned Phase 2

### Planned
- Power on/off switch
- Keep Warm toggle switch
- Temperature preset selector (write)
- Descale Reset button
- Local alexapy extensions for ToggleController/ModeController write support