"""Config flow for Swan Smart Kettle."""

from __future__ import annotations

import logging
import voluptuous as vol
from typing import Any

try:
    from homeassistant.config_entries import ConfigEntryState
except ImportError:
    # Fallback for older HA versions where ConfigEntryState might not be available
    from enum import Enum

    class ConfigEntryState(Enum):
        LOADED = "loaded"
        NOT_LOADED = "not_loaded"
        SETUP_ERROR = "setup_error"
        SETUP_IN_PROGRESS = "setup_in_progress"
        SETUP_RETRY = "setup_retry"
        FAILED = "failed"

from homeassistant.config_entries import ConfigEntry, ConfigFlow, OptionsFlow
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers.selector import (
    EntitySelector,
    EntitySelectorConfig,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .const import (
    CONF_AMP_ENTRY_ID,
    CONF_KETTLE_ENDPOINT_ID,
    DOMAIN,
    LOGGER_NAME,
)

_LOGGER = logging.getLogger(LOGGER_NAME)


class SwanKettleConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Swan Smart Kettle."""

    VERSION = 1
    MINOR_VERSION = 1

    def __init__(self) -> None:
        """Initialize the config flow."""
        self._amp_entries: list[dict[str, Any]] = []
        self._kettle_options: list[dict[str, Any]] = []

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the initial step."""
        try:
            # Find all Alexa Media Player config entries
            all_amp_entries = self.hass.config_entries.async_entries("alexa_media")
            _LOGGER.debug("Found %d alexa_media config entries", len(all_amp_entries))
            
            amp_entries = []
            for entry in all_amp_entries:
                _LOGGER.debug(
                    "AMP entry: entry_id=%s, title=%s, state=%s, state_value=%s, has_runtime_data=%s, has_login_obj=%s",
                    entry.entry_id,
                    entry.title,
                    entry.state,
                    getattr(entry.state, 'value', 'N/A'),
                    bool(getattr(entry, "runtime_data", None)),
                    bool(getattr(getattr(entry, "runtime_data", None), "login_obj", None)),
                )
                if entry.state == ConfigEntryState.LOADED:
                    runtime_data = getattr(entry, "runtime_data", None)
                    if runtime_data and getattr(runtime_data, "login_obj", None):
                        amp_entries.append(entry)
                    else:
                        _LOGGER.debug("AMP entry %s is LOADED but missing runtime_data or login_obj", entry.entry_id)
                else:
                    _LOGGER.debug("AMP entry %s is not LOADED (state=%s)", entry.entry_id, entry.state)

            if not amp_entries:
                _LOGGER.warning("No authenticated Alexa Media Player entries found after filtering")
                return self.async_abort(
                    reason="no_amp",
                    description_placeholders={
                        "message": "No authenticated Alexa Media Player integration found. "
                        "Please set up and authenticate Alexa Media Player first."
                    },
                )

            self._amp_entries = [
                {"entry_id": entry.entry_id, "title": entry.title}
                for entry in amp_entries
            ]

            # If only one AMP entry, skip to kettle selection
            if len(self._amp_entries) == 1:
                self._amp_entry_id = self._amp_entries[0]["entry_id"]
                return await self.async_step_select_kettle()

            return self.async_show_form(
                step_id="select_amp",
                data_schema=self._get_amp_schema(),
            )
        except Exception as err:
            _LOGGER.exception("Error in async_step_user: %s", err)
            return self.async_abort(
                reason="unknown",
                description_placeholders={"message": f"Unexpected error: {err}"},
            )

    def _get_amp_schema(self):
        """Get the schema for AMP selection."""
        options = [
            {"value": entry["entry_id"], "label": entry["title"]}
            for entry in self._amp_entries
        ]
        return self.add_suggested_values_to_schema(
            SelectSelector(
                SelectSelectorConfig(
                    options=options,
                    mode=SelectSelectorMode.DROPDOWN,
                    translation_key="amp_entry",
                )
            ),
            {CONF_AMP_ENTRY_ID: ""},
        )

    async def async_step_select_amp(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle AMP selection."""
        if user_input is None:
            return self.async_show_form(
                step_id="select_amp",
                data_schema=self._get_amp_schema(),
            )

        return await self.async_step_select_kettle(user_input)

    async def async_step_select_kettle(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle kettle selection."""
        try:
            amp_entry_id = user_input.get(CONF_AMP_ENTRY_ID) if user_input else None

            # If we came from select_amp, store the AMP entry ID
            if amp_entry_id:
                self._amp_entry_id = amp_entry_id
            elif not hasattr(self, "_amp_entry_id"):
                return self.async_abort(reason="missing_amp")

            # Discover kettles from the selected AMP entry
            await self._discover_kettles()

            if not self._kettle_options:
                return self.async_abort(
                    reason="no_kettles",
                    description_placeholders={
                        "message": "No Swan kettles found in the selected Alexa account. "
                        "Please ensure the kettle is set up in the Alexa app."
                    },
                )

            if user_input is not None:
                return self.async_create_entry(
                    title=f"Swan Kettle ({user_input[CONF_KETTLE_ENDPOINT_ID]})",
                    data={
                        CONF_AMP_ENTRY_ID: self._amp_entry_id,
                        CONF_KETTLE_ENDPOINT_ID: user_input[CONF_KETTLE_ENDPOINT_ID],
                    },
                )

            data_schema = vol.Schema({
                vol.Required(CONF_KETTLE_ENDPOINT_ID): SelectSelector(
                    SelectSelectorConfig(
                        options=self._kettle_options,
                        mode=SelectSelectorMode.DROPDOWN,
                        translation_key="kettle",
                    )
                )
            })

            return self.async_show_form(
                step_id="select_kettle",
                data_schema=self.add_suggested_values_to_schema(
                    data_schema, {CONF_KETTLE_ENDPOINT_ID: ""}
                ),
            )
        except Exception as err:
            _LOGGER.exception("Error in async_step_select_kettle: %s", err)
            return self.async_abort(
                reason="unknown",
                description_placeholders={"message": f"Unexpected error: {err}"},
            )

    async def _discover_kettles(self) -> None:
        """Discover kettles from the Alexa Media Player entry."""
        try:
            amp_entry = self.hass.config_entries.async_get_entry(self._amp_entry_id)
            if not amp_entry:
                _LOGGER.debug("AMP entry not found: %s", self._amp_entry_id)
                return

            runtime_data = getattr(amp_entry, "runtime_data", None)
            if not runtime_data:
                _LOGGER.debug("AMP entry %s has no runtime_data", self._amp_entry_id)
                return

            login_obj = getattr(runtime_data, "login_obj", None)
            if not login_obj:
                _LOGGER.debug("AMP entry %s runtime_data has no login_obj", self._amp_entry_id)
                return

            from alexapy import AlexaAPI
            _LOGGER.debug("Calling AlexaAPI.get_devices_gql for kettle discovery")
            endpoints = await AlexaAPI.get_devices_gql(login_obj)
            if not endpoints:
                _LOGGER.debug("No endpoints returned from get_devices_gql")
                return

            _LOGGER.debug("Found %d endpoints, filtering for kettles", len(endpoints))
            for ep in endpoints:
                appliance_id = ep.get("legacyAppliance", {}).get("applianceId", "")
                if "AAA_SonarCloudService_" in appliance_id:
                    friendly_name = ep.get("friendlyName", "Unknown Kettle")
                    endpoint_id = ep.get("id", "")
                    self._kettle_options.append({
                        "value": endpoint_id,
                        "label": f"{friendly_name} ({endpoint_id})",
                    })

            if not self._kettle_options:
                _LOGGER.warning("No kettles found with AAA_SonarCloudService_ prefix")
        except Exception as err:
            _LOGGER.exception("Error in _discover_kettles: %s", err)
            raise

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Create the options flow."""
        return SwanKettleOptionsFlow(config_entry)


class SwanKettleOptionsFlow(OptionsFlow):
    """Handle options flow for Swan Kettle."""

    def __init__(self, config_entry: ConfigEntry) -> None:
        """Initialize options flow."""
        self.config_entry = config_entry

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Manage the options."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(
                self._get_options_schema(),
                self.config_entry.options,
            ),
        )

    def _get_options_schema(self):
        """Get the options schema."""
        from homeassistant.helpers.selector import (
            NumberSelector,
            NumberSelectorConfig,
            NumberSelectorMode,
        )

        return self.hass.data.get("swan_kettle_options_schema") or self._create_schema()

    def _create_schema(self):
        """Create the options schema."""
        from homeassistant.helpers.selector import (
            NumberSelector,
            NumberSelectorConfig,
            NumberSelectorMode,
        )
        import voluptuous as vol

        return vol.Schema({
            vol.Optional(
                "scan_interval",
                default=60,
            ): NumberSelector(
                NumberSelectorConfig(
                    min=10,
                    max=300,
                    step=10,
                    mode=NumberSelectorMode.SLIDER,
                    unit_of_measurement="seconds",
                )
            ),
        })