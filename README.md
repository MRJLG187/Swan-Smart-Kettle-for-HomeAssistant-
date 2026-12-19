# Swan Smart Kettle - Home Assistant Integration

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-orange.svg?style=for-the-badge)](https://github.com/hacs/integration)
[![Development](https://img.shields.io/badge/Phase-3-green.svg?style=for-the-badge)]()

Home Assistant custom integration for the **Swan SK14650BLKN Alexa Smart Kettle**, providing monitoring and control capabilities through the existing Alexa Media Player integration.

---

## Supported Device

| Manufacturer | Model | Product Name |
|-------------|-------|--------------|
| Swan | SK14650BLKN | Alexa Smart Kettle |

---

## Current Functionality

The integration provides monitoring and control of the Swan Smart Kettle through the existing Alexa Media Player integration.

### Available Entities

| Entity ID | Type | Description |
|-----------|------|-------------|
| `switch.swan_kettle_power` | Switch | Power the kettle ON/OFF (PowerController) |
| `select.swan_kettle_temperature_preset` | Select | Temperature preset selection: 40°C / 60°C / 80°C / 85°C / 90°C / 100°C (Boil) |
| `switch.swan_kettle_keep_warm` | Switch | Keep Warm function ON/OFF |
| `sensor.swan_kettle_water_temperature` | Sensor | Current water temperature in °C |
| `sensor.swan_kettle_status` | Sensor | Operating status: Off / Heating / Keeping Warm / Low on Water |
| `sensor.swan_kettle_temperature_preset` | Sensor | Currently selected temperature preset |
| `sensor.swan_kettle_descale_countdown` | Sensor | Descale countdown (unitless 0-500, unit unknown) |
| `binary_sensor.swan_kettle_online` | Binary Sensor | Kettle connectivity status |

---

## Requirements

- **Home Assistant Core** 2026.11.1 or newer
- **Alexa Media Player** custom integration (must be installed and authenticated)
- **Amazon UK account** with the kettle configured in the Alexa app

---

## Installation

### HACS (Recommended)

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
- **Polling**: 60-second interval (configurable via options)
- **Communication**: Uses Alexa's Smart Home API via GraphQL mutations

---

## Important Safety Information

⚠️ **Please read carefully before use:**

- **Changing the temperature preset may start the kettle heating.** This is observed physical behavior - selecting a temperature preset can activate the heating element.
- **Power control operates the physical kettle.** The power switch directly controls the kettle's heating element.
- **Keep Warm can be controlled independently.** The Keep Warm function operates independently of the power switch and temperature preset.
- **Descale Reset is NOT implemented.** ToggleController instance 16 may be associated with a descale reset, but its purpose and physical behaviour are unverified. Do not implement or activate it.
- **Online status is not currently reliable.** Alexa reports `UNREACHABLE` despite successful communication. The online sensor shows "Offline" for `UNREACHABLE` and "Unknown" for other states.
- **Descaler Level is not currently exposed.** The sensor exists but may not provide meaningful data.
- **No local control.** The integration requires internet connectivity for Alexa cloud API access.
- **Requires Alexa Media Player.** Cannot operate standalone without the AMP integration.

---

## Important Safety Notes

- **Temperature preset selection can start heating.** When the kettle is powered on, changing the temperature preset may activate the heating element. This is observed physical behavior.
- **Keep Warm is independent.** The Keep Warm function can be toggled independently of the power switch and temperature preset.
- **Power switch controls the heating element directly.** Turning power off will stop any active heating.
- **Descale Reset is NOT implemented.** ToggleController instance 16 may be associated with a descale reset, but its purpose and physical behaviour are unverified. Do not implement or activate it.

---

## Architecture

- **Authentication**: Reuses Alexa Media Player's existing `AlexaLogin` session - no separate Amazon login
- **Data Retrieval**: 
  - Primary: GraphQL API (`AlexaAPI.get_entity_state_gql`)
  - Fallback: Legacy Phoenix API (`AlexaAPI.get_entity_state`) for capabilities not in GraphQL query
- **Polling**: 60-second interval (configurable via options)
- **Communication**: Uses Alexa's Smart Home API via GraphQL mutations

---

## Known Limitations

- **Descale countdown unit unknown** - device reports unitless value 0-500
- **Descaler level & operating status** - may only be available via legacy Phoenix API fallback
- **Temperature preset** - selecting a preset may activate heating (documented behavior)
- **No local control** - requires internet for Alexa cloud API
- **Requires Alexa Media Player** - cannot operate standalone
- **Online status unreliable** - Alexa reports `UNREACHABLE` despite successful communication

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

### Commands fail
- Check Home Assistant logs for `swan_kettle` errors
- Verify Alexa Media Player session is still valid
- Try restarting Home Assistant

---

## Development Status

| Phase | Status | Description |
|-------|--------|-------------|
| 1 | ✅ Complete | Power ON/OFF control |
| 2 | ✅ Complete | Temperature preset selection |
| 3 | ✅ Complete | Keep Warm ON/OFF control |
| 4 | 🚫 Not Implemented | Descale Reset (safety concerns) |

---

## Privacy and Security

This integration **reuses the existing Alexa Media Player authentication session** and does not request separate Amazon credentials. No Amazon passwords, cookies, or tokens are stored by this integration. All communication goes through the existing authenticated AMP session.

---

## License

MIT License - see [LICENSE](LICENSE) file.

---

## Credits

- Built on [Alexa Media Player](https://github.com/alandtse/alexa_media_player)
- Uses [alexapy](https://github.com/keatontaylor/alexapy) for Alexa API communication
- Swan SK14650BLKN uses Amazon Alexa Connect Kit (ACK) module