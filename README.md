# Swan Smart Kettle - Home Assistant Integration

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-orange.svg?style=for-the-badge)](https://github.com/hacs/integration)
[![Development](https://img.shields.io/badge/Phase-1-blue.svg?style=for-the-badge)]()

Home Assistant custom integration for the **Swan SK14650BLKN Alexa Smart Kettle**, providing monitoring capabilities through the existing Alexa Media Player integration.

> ⚠️ **Early Development Version** - This integration is currently **read-only (Phase 1)**. No kettle controls are implemented.

---

## Supported Device

| Manufacturer | Model | Product Name |
|-------------|-------|--------------|
| Swan | SK14650BLKN | Alexa Smart Kettle |

---

## Phase 1 Functionality (Current)

This integration provides **monitoring only** - no kettle controls.

### Available Entities

| Entity ID | Type | Description |
|-----------|------|-------------|
| `sensor.swan_kettle_water_temperature` | Sensor | Current water temperature in °C (RangeController instance 11) |
| `sensor.swan_kettle_descale_countdown` | Sensor | Descale countdown (unitless 0-500, unit unknown) |
| `sensor.swan_kettle_status` | Sensor | Operating status: Off / Heating / Keeping Warm / Low on Water |
| `sensor.swan_kettle_temperature_preset` | Sensor | Selected temperature preset: 40°C / 60°C / 80°C / 85°C / 90°C / 100°C |
| `sensor.swan_kettle_descaler_level` | Sensor | Descaler level (if available via Alexa API) |
| `binary_sensor.swan_kettle_online` | Binary Sensor | Kettle connectivity status |

---

## Requirements

- **Home Assistant Core** 2026.11.1 or newer
- **Alexa Media Player** custom integration (must be installed and authenticated)
- **Amazon UK account** with the kettle configured in the Alexa app

---

## Installation

### HACS (Recommended - once published)

1. Open HACS → Integrations → **+ Explore & Download Repositories**
2. Search for "Swan Smart Kettle"
3. Install the integration
4. Restart Home Assistant
5. Add via Settings → Devices & Services → Add Integration → "Swan Smart Kettle"

### Manual Installation

1. Copy the `custom_components/swan_kettle` folder to your Home Assistant `config/custom_components/` directory
2. Restart Home Assistant
3. Add via Settings → Devices & Services → Add Integration → "Swan Smart Kettle"

---

## Configuration

The integration **automatically discovers** your kettle through the existing Alexa Media Player integration:

1. Select your authenticated Alexa Media Player instance
2. Select the Swan kettle from the discovered devices
3. No Amazon credentials required - reuses AMP's authenticated session

---

## Architecture

- **Authentication**: Reuses Alexa Media Player's existing `AlexaLogin` session - no separate Amazon login
- **Data Retrieval**: 
  - Primary: GraphQL API (`AlexaAPI.get_entity_state_gql`)
  - Fallback: Legacy Phoenix API (`AlexaAPI.get_entity_state`) for capabilities not in GraphQL query
- **Polling**: 60-second interval (configurable)
- **No write operations** - strictly read-only in Phase 1

---

## Known Limitations

- **Descale countdown unit unknown** - device reports unitless value 0-500
- **Descaler level & operating status** - may only be available via legacy Phoenix API fallback
- **Temperature preset** - read-only in Phase 1; cannot change presets
- **No local control** - requires internet for Alexa cloud API
- **Requires Alexa Media Player** - cannot operate standalone

---

## Phase 2 (Planned)

Future development may add:
- Power on/off control
- Keep Warm toggle
- Temperature preset selection
- Descale Reset button

---

## Troubleshooting

### No kettles discovered
- Ensure kettle is set up in Alexa app and shows as "First kettle"
- Verify Alexa Media Player is authenticated and working
- Check that kettle appears in Alexa app device list

### Entities show "Unavailable"
- Check Home Assistant logs for `swan_kettle` errors
- Verify Alexa Media Player session is still valid
- Try restarting Home Assistant

### Config flow errors
- "No authenticated Alexa Media Player" → Set up and authenticate AMP first
- "No kettles discovered" → Verify kettle is in Alexa app and powered on

---

## Development Status

| Phase | Status | Description |
|-------|--------|-------------|
| 1 | ✅ Complete | Read-only monitoring |
| 2 | 🔄 Planned | Basic controls (power, keep warm, presets) |
| 3 | 📋 Planned | Advanced features, local control investigation |

---

## License

MIT License - see [LICENSE](LICENSE) file.

---

## Credits

- Built on [Alexa Media Player](https://github.com/alandtse/alexa_media_player)
- Uses [alexapy](https://github.com/keatontaylor/alexapy) for Alexa API communication
- Swan SK14650BLKN uses Amazon Alexa Connect Kit (ACK) module