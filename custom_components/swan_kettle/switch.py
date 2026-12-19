"""Switch platform for Swan Smart Kettle."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from alexapy import AlexaAPI
from alexapy.errors import AlexapyConnectionError, AlexapyLoginError

from .const import (
    DOMAIN,
    LOGGER_NAME,
    CONF_AMP_ENTRY_ID,
    CONF_KETTLE_ENDPOINT_ID,
)
from .coordinator import SwanKettleCoordinator
from .entity import SwanKettleEntity

_LOGGER = logging.getLogger(LOGGER_NAME)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Swan Kettle switch."""
    coordinator: SwanKettleCoordinator = hass.data[DOMAIN][config_entry.entry_id]
    async_add_entities([SwanKettlePowerSwitch(coordinator)])


class SwanKettlePowerSwitch(SwanKettleEntity, SwitchEntity):
    """Power switch for Swan Smart Kettle."""

    _attr_name = "Power"
    _attr_icon = "mdi:kettle"

    def __init__(self, coordinator: SwanKettleCoordinator) -> None:
        """Initialize the power switch."""
        super().__init__(coordinator, "power")
        self._attr_name = "Power"
        self._attr_unique_id = f"{coordinator.kettle_endpoint_id}_power"

    @property
    def is_on(self) -> bool | None:
        """Return True if the kettle is powered on."""
        power_state = self.coordinator.data.get("power_state")
        if power_state is None:
            return None
        return power_state == "ON"

    @property
    def available(self) -> bool:
        """Return True if power state data is available."""
        return (
            super().available
            and "power_state" in self.coordinator.data
            and self.coordinator.data["power_state"] is not None
        )

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn the kettle on."""
        await self._async_set_power(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the kettle off."""
        await self._async_set_power(False)

    async def _async_set_power(self, power_on: bool) -> None:
        """Set the kettle power state via Alexa."""
        login = self.coordinator._get_alexa_login()
        if not login:
            _LOGGER.error("Alexa Media Player session not available")
            raise HomeAssistantError("Alexa Media Player session not available")

        try:
            _LOGGER.debug("Setting kettle power to %s", "ON" if power_on else "OFF")
            response = await AlexaAPI.set_light_state(
                login,
                self.coordinator.kettle_entity_id,
                power_on=power_on,
            )

            if response is None:
                _LOGGER.error("Alexa API returned no response for power command")
                raise HomeAssistantError("Kettle did not respond to power command")

            # Check if the command was acknowledged
            control_responses = response.get("controlResponses")
            if control_responses is None:
                _LOGGER.warning("No controlResponses in Alexa response: %s", response)
            elif isinstance(control_responses, list):
                for ctrl_resp in control_responses:
                    if not isinstance(ctrl_resp, dict) or ctrl_resp.get("code") != "SUCCESS":
                        _LOGGER.error("Kettle power command failed: %s", ctrl_resp)
                        raise HomeAssistantError("Kettle rejected power command")

            # Optimistically update state, will be confirmed on next poll
            self.coordinator.data["power_state"] = "ON" if power_on else "OFF"
            self.async_write_ha_state()

            # Request a refresh to confirm state
            await self.coordinator.async_request_refresh()

        except AlexapyLoginError as err:
            _LOGGER.error("Alexa login error when setting power: %s", err)
            raise HomeAssistantError("Alexa session expired, please re-authenticate") from err
        except AlexapyConnectionError as err:
            _LOGGER.error("Alexa connection error when setting power: %s", err)
            raise HomeAssistantError("Failed to communicate with Alexa") from err
        except Exception as err:
            _LOGGER.exception("Unexpected error setting kettle power: %s", err)
            raise HomeAssistantError(f"Failed to set kettle power: {err}") from err