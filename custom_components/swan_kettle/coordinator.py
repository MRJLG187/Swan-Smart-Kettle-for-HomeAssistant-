"""Data update coordinator for Swan Smart Kettle."""

from __future__ import annotations

import asyncio
import logging
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    CAPABILITY_ENDPOINT_HEALTH,
    CAPABILITY_INVENTORY_LEVEL_SENSOR,
    CAPABILITY_MODE_CONTROLLER,
    CAPABILITY_POWER_CONTROLLER,
    CAPABILITY_RANGE_CONTROLLER,
    CAPABILITY_TOGGLE_CONTROLLER,
    CONF_AMP_ENTRY_ID,
    CONF_KETTLE_ENDPOINT_ID,
    CONNECTIVITY_MAP,
    DEFAULT_SCAN_INTERVAL,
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
    PROP_CONNECTIVITY,
    PROP_LEVEL,
    PROP_MODE,
    PROP_POWER_STATE,
    PROP_RANGE_VALUE,
    PROP_TOGGLE_STATE,
    TEMPERATURE_PRESET_MAP,
    TOGGLE_STATE_MAP,
)

_LOGGER = logging.getLogger(LOGGER_NAME)


class SwanKettleCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinate data retrieval from the Swan kettle via Alexa API."""

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: ConfigEntry,
        amp_entry_id: str,
        kettle_endpoint_id: str,
        kettle_entity_id: str,
    ) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_kettle",
            update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL),
        )
        self._amp_entry_id = amp_entry_id
        self._kettle_endpoint_id = kettle_endpoint_id
        self._kettle_entity_id = kettle_entity_id
        self._config_entry = config_entry
        self._endpoints: list[dict[str, Any]] | None = None
        self._last_successful_data: dict[str, Any] | None = None

    @property
    def amp_entry_id(self) -> str:
        """Return the Alexa Media Player config entry ID."""
        return self._amp_entry_id

    @property
    def kettle_endpoint_id(self) -> str:
        """Return the kettle endpoint ID."""
        return self._kettle_endpoint_id

    @property
    def kettle_entity_id(self) -> str:
        """Return the kettle legacy entity ID."""
        return self._kettle_entity_id

    def _get_alexa_login(self) -> Any | None:
        """Get the AlexaLogin object from the AMP integration."""
        amp_entry = self.hass.config_entries.async_get_entry(self._amp_entry_id)
        if not amp_entry:
            _LOGGER.warning("Alexa Media Player config entry not found: %s", self._amp_entry_id)
            return None

        runtime_data = getattr(amp_entry, "runtime_data", None)
        if not runtime_data:
            _LOGGER.warning("Alexa Media Player runtime data not available")
            return None

        login_obj = getattr(runtime_data, "login_obj", None)
        if not login_obj:
            _LOGGER.warning("Alexa Media Player login object not available")
            return None

        return login_obj

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch data from the kettle via Alexa API."""
        login = self._get_alexa_login()
        if not login:
            raise UpdateFailed("Alexa Media Player session not available")

        try:
            # Ensure we have endpoints cached
            if self._endpoints is None:
                _LOGGER.debug("Fetching device endpoints")
                self._endpoints = await self._fetch_endpoints(login)

            # Fetch state via GraphQL (primary)
            gql_state = await self._fetch_gql_state(login)

            # Fetch state via legacy Phoenix API (fallback for missing capabilities)
            legacy_state = await self._fetch_legacy_state(login)

            # Merge and normalize
            merged_data = self._merge_state(gql_state, legacy_state)

            if merged_data:
                self._last_successful_data = merged_data
                return merged_data

            # Return cached data if available
            if self._last_successful_data:
                _LOGGER.warning("API returned no data, using cached values")
                return self._last_successful_data

            raise UpdateFailed("No data returned from Alexa API")

        except Exception as err:
            _LOGGER.exception("Error fetching kettle data: %s", err)
            if self._last_successful_data:
                _LOGGER.warning("Using cached data due to error")
                return self._last_successful_data
            raise UpdateFailed(f"Failed to fetch data: {err}") from err

    async def _fetch_endpoints(self, login: Any) -> list[dict[str, Any]]:
        """Fetch device endpoints from Alexa."""
        from alexapy import AlexaAPI
        endpoints = await AlexaAPI.get_devices_gql(login)
        if not endpoints:
            _LOGGER.warning("No endpoints returned from get_devices_gql")
            return []
        _LOGGER.debug("Found %d endpoints", len(endpoints))
        return endpoints

    async def _fetch_gql_state(self, login: Any) -> dict[str, list[dict[str, Any]]] | None:
        """Fetch kettle state via GraphQL API."""
        from alexapy import AlexaAPI
        try:
            state = await AlexaAPI.get_entity_state_gql(
                login,
                [self._kettle_entity_id],
                endpoints=self._endpoints or [],
            )
            if state:
                _LOGGER.debug("GraphQL state fetched for %d entities", len(state))
            return state
        except Exception as err:
            _LOGGER.warning("GraphQL state fetch failed: %s", err)
            return None

    async def _fetch_legacy_state(self, login: Any) -> dict[str, Any] | None:
        """Fetch kettle state via legacy Phoenix API (for missing capabilities)."""
        from alexapy import AlexaAPI
        try:
            state = await AlexaAPI.get_entity_state(
                login,
                entity_ids=[self._kettle_entity_id],
            )
            if state:
                _LOGGER.debug("Legacy state fetched")
            return state
        except Exception as err:
            _LOGGER.warning("Legacy state fetch failed: %s", err)
            return None

    def _merge_state(
        self,
        gql_state: dict[str, list[dict[str, Any]]] | None,
        legacy_state: dict[str, Any] | None,
    ) -> dict[str, Any]:
        """Merge and normalize state from both API sources."""
        merged: dict[str, Any] = {}

        # Start with GraphQL data (more structured)
        if gql_state and self._kettle_entity_id in gql_state:
            for cap in gql_state[self._kettle_entity_id]:
                self._process_capability(merged, cap)

        # Supplement with legacy data
        if legacy_state and "deviceStates" in legacy_state:
            for device_state in legacy_state["deviceStates"]:
                entity_id = device_state.get("entity", {}).get("entityId")
                if entity_id == self._kettle_entity_id:
                    for cap_state in device_state.get("capabilityStates", []):
                        try:
                            import json
                            cap = json.loads(cap_state)
                            self._process_capability(merged, cap)
                        except Exception:
                            continue

        return merged

    def _process_capability(self, merged: dict[str, Any], cap: dict[str, Any]) -> None:
        """Process a single capability state."""
        namespace = cap.get("namespace")
        name = cap.get("name")
        instance = cap.get("instance")
        value = cap.get("value")

        if not namespace or not name:
            return

        # PowerController
        if namespace == "Alexa.PowerController" and name == "powerState":
            merged["power_state"] = value

        # RangeController
        elif namespace == "Alexa.RangeController" and name == "rangeValue":
            if instance == "11":
                merged["water_temperature"] = value
            elif instance == "17":
                merged["descale_countdown"] = value

        # ToggleController
        elif namespace == "Alexa.ToggleController" and name == "toggleState":
            if instance == "14":
                merged["keep_warm"] = value
            elif instance == "15":
                merged["swan_toggle"] = value
            elif instance == "16":
                merged["descale_reset"] = value

        # ModeController
        elif namespace == "Alexa.ModeController" and name == "mode":
            if instance == "12":
                merged["operating_status"] = value
            elif instance == "13":
                merged["temperature_preset"] = value

        # EndpointHealth
        elif namespace == "Alexa.EndpointHealth" and name == "connectivity":
            merged["connectivity"] = value

        # InventoryLevelSensor
        elif namespace == "Alexa.InventoryLevelSensor" and name == "level":
            if instance == "18":
                merged["descaler_level"] = value


from .const import DOMAIN