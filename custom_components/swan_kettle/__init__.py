"""Swan Smart Kettle integration for Home Assistant."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import device_registry as dr

from .const import (
    CONF_AMP_ENTRY_ID,
    CONF_KETTLE_ENDPOINT_ID,
    DOMAIN,
    LOGGER_NAME,
)
from .coordinator import SwanKettleCoordinator

_LOGGER = logging.getLogger(LOGGER_NAME)

PLATFORMS: list[str] = ["sensor", "binary_sensor", "switch", "select"]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Swan Kettle from a config entry."""
    amp_entry_id = entry.data.get(CONF_AMP_ENTRY_ID)
    kettle_endpoint_id = entry.data.get(CONF_KETTLE_ENDPOINT_ID)

    if not amp_entry_id or not kettle_endpoint_id:
        _LOGGER.error("Missing required configuration data")
        return False

    # Verify AMP entry exists and has valid runtime data
    amp_entry = hass.config_entries.async_get_entry(amp_entry_id)
    if not amp_entry:
        _LOGGER.error("Alexa Media Player config entry not found: %s", amp_entry_id)
        raise ConfigEntryNotReady("Alexa Media Player integration not found")

    runtime_data = getattr(amp_entry, "runtime_data", None)
    if not runtime_data or not getattr(runtime_data, "login_obj", None):
        _LOGGER.error("Alexa Media Player not authenticated or not ready")
        raise ConfigEntryNotReady("Alexa Media Player not authenticated")

    # Extract kettle entity ID from endpoint ID
    # The legacy entity ID is the UUID part of the endpoint ID
    # Endpoint ID format: amzn1.alexa.endpoint.<uuid>
    kettle_entity_id = kettle_endpoint_id.replace("amzn1.alexa.endpoint.", "")

    coordinator = SwanKettleCoordinator(
        hass=hass,
        config_entry=entry,
        amp_entry_id=amp_entry_id,
        kettle_endpoint_id=kettle_endpoint_id,
        kettle_entity_id=kettle_entity_id,
    )

    try:
        await coordinator.async_config_entry_first_refresh()
    except Exception as err:
        _LOGGER.error("Failed to initialize Swan Kettle coordinator: %s", err)
        raise ConfigEntryNotReady(f"Failed to connect to kettle: {err}") from err

    # Register device in device registry
    device_registry = dr.async_get(hass)
    device_registry.async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, kettle_endpoint_id)},
        manufacturer="Swan Brand",
        model="A3M8SVUQCPXKFP",
        name="Swan Smart Kettle",
        configuration_url="https://alexa.amazon.co.uk",
    )

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    # Register update listener for options changes
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))

    _LOGGER.info("Swan Kettle integration set up successfully")
    return True


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Handle options update."""
    _LOGGER.debug("Options updated for %s, reloading", entry.entry_id)
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return unload_ok


async def async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload config entry."""
    await async_unload_entry(hass, entry)
    await async_setup_entry(hass, entry)