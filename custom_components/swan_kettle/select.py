"""Select platform for Swan Smart Kettle."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from alexapy import AlexaAPI
from alexapy.errors import AlexapyConnectionError, AlexapyLoginError
from alexapy.smart_home_state import SET_ENDPOINT_FEATURES_MUTATION
from alexapy.helpers import get_json_value

from .const import (
    DOMAIN,
    LOGGER_NAME,
    CONF_AMP_ENTRY_ID,
    CONF_KETTLE_ENDPOINT_ID,
    INSTANCE_TEMPERATURE_PRESET,
    TEMPERATURE_PRESET_MAP,
)
from .coordinator import SwanKettleCoordinator
from .entity import SwanKettleEntity

_LOGGER = logging.getLogger(LOGGER_NAME)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Swan Kettle select."""
    coordinator: SwanKettleCoordinator = hass.data[DOMAIN][config_entry.entry_id]
    async_add_entities([SwanKettleTemperaturePresetSelect(coordinator)])


class SwanKettleTemperaturePresetSelect(SwanKettleEntity, SelectEntity):
    """Temperature preset select for Swan Smart Kettle."""

    _attr_icon = "mdi:thermometer"
    _attr_options = ["40°C", "60°C", "80°C", "85°C", "90°C", "100°C / Boil"]

    def __init__(self, coordinator: SwanKettleCoordinator) -> None:
        """Initialize the temperature preset select."""
        super().__init__(coordinator, "temperature_preset")
        self._attr_name = "Temperature Preset"
        self._attr_unique_id = f"{coordinator.kettle_endpoint_id}_temperature_preset"

    @property
    def current_option(self) -> str | None:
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

    async def async_select_option(self, option: str) -> None:
        """Change the temperature preset."""
        # Find the mode value for the selected option
        mode_value = None
        for key, value in TEMPERATURE_PRESET_MAP.items():
            if value == option:
                mode_value = key
                break

        if mode_value is None:
            _LOGGER.error("Unknown temperature preset option: %s", option)
            raise HomeAssistantError(f"Unknown temperature preset: {option}")

        await self._async_set_mode(mode_value)

    async def _async_set_mode(self, mode_value: str) -> None:
        """Set the kettle temperature preset via Alexa ModeController."""
        login = self.coordinator._get_alexa_login()
        if not login:
            _LOGGER.error("Alexa Media Player session not available")
            raise HomeAssistantError("Alexa Media Player session not available")

        try:
            _LOGGER.debug("Setting kettle temperature preset to mode %s", mode_value)

            # Use the GraphQL mutation to set the mode
            response = await self._async_set_endpoint_mode(login, mode_value)

            if response is None:
                _LOGGER.error("Alexa API returned no response for mode command")
                raise HomeAssistantError("Kettle did not respond to mode command")

            # Check if the command was acknowledged
            control_responses = response.get("controlResponses")
            if control_responses is None:
                _LOGGER.warning("No controlResponses in Alexa response: %s", response)
            elif isinstance(control_responses, list):
                for ctrl_resp in control_responses:
                    if not isinstance(ctrl_resp, dict) or ctrl_resp.get("code") != "SUCCESS":
                        _LOGGER.error("Kettle mode command failed: %s", ctrl_resp)
                        raise HomeAssistantError("Kettle rejected mode command")

            # Optimistically update state, will be confirmed on next poll
            self.coordinator.data["temperature_preset"] = mode_value
            self.async_write_ha_state()

            # Request a refresh to confirm state
            await self.coordinator.async_request_refresh()

        except AlexapyLoginError as err:
            _LOGGER.error("Alexa login error when setting mode: %s", err)
            raise HomeAssistantError("Alexa session expired, please re-authenticate") from err
        except AlexapyConnectionError as err:
            _LOGGER.error("Alexa connection error when setting mode: %s", err)
            raise HomeAssistantError("Failed to communicate with Alexa") from err
        except Exception as err:
            _LOGGER.exception("Unexpected error setting kettle mode: %s", err)
            raise HomeAssistantError(f"Failed to set kettle mode: {err}") from err

    async def _async_set_endpoint_mode(
        self,
        login: Any,
        mode_value: str,
    ) -> dict[str, Any] | None:
        """Set the mode via Alexa GraphQL mutation."""
        try:
            _LOGGER.debug(
                "Setting endpoint mode: endpoint=%s, instance=%s, mode=%s",
                self.coordinator.kettle_endpoint_id,
                INSTANCE_TEMPERATURE_PRESET,
                mode_value,
            )

            response = await AlexaAPI._static_request(
                "post",
                login,
                "/nexus/v1/graphql",
                data={
                    "operationName": "setEndpointFeatures",
                    "query": SET_ENDPOINT_FEATURES_MUTATION,
                    "variables": {
                        "setEndpointFeaturesInput": {
                            "featureControlRequests": [
                                {
                                    "endpointId": self.coordinator.kettle_endpoint_id,
                                    "featureName": "mode",
                                    "instance": INSTANCE_TEMPERATURE_PRESET,
                                    "featureOperationName": "setMode",
                                    "payload": {"mode": mode_value},
                                }
                            ]
                        }
                    },
                }
            )

            if response is None or isinstance(response, tuple) or not (200 <= response.status < 300):
                _LOGGER.error("GraphQL request failed with status: %s", getattr(response, "status", "unknown"))
                return None

            body, valid = await get_json_value(response, None, dict)
            if not valid:
                _LOGGER.error("Invalid JSON response from Alexa")
                return None

            return body

        except (AlexapyConnectionError, AlexapyLoginError) as err:
            _LOGGER.error("Alexa API error when setting mode: %s", err)
            raise
        except Exception as err:
            _LOGGER.exception("Unexpected error in _async_set_endpoint_mode: %s", err)
            raise