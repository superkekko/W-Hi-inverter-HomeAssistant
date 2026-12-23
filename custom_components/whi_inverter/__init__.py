"""Western CO W-Hi hybrid inverter."""

from __future__ import annotations

from homeassistant.const import CONF_HOST, CONF_PORT, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.event import async_track_time_change

from .const import CONF_SLAVE
from .coordinator import WHiConfigEntry, WHiCoordinator, energy_store
from .modbus import WHiClient

PLATFORMS = [Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: WHiConfigEntry) -> bool:
    client = WHiClient(
        entry.data[CONF_HOST], entry.data[CONF_PORT], entry.data[CONF_SLAVE]
    )
    coordinator = WHiCoordinator(hass, entry, client)
    await coordinator.async_load_energy()
    try:
        await coordinator.async_config_entry_first_refresh()
    except Exception:
        client.close()
        raise
    entry.runtime_data = coordinator
    entry.async_on_unload(
        async_track_time_change(
            hass, coordinator.async_midnight, hour=0, minute=0, second=0
        )
    )
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


async def _async_reload(hass: HomeAssistant, entry: WHiConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: WHiConfigEntry) -> bool:
    if ok := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        await entry.runtime_data.async_save_energy()
        entry.runtime_data.client.close()
    return ok


async def async_remove_entry(hass: HomeAssistant, entry: WHiConfigEntry) -> None:
    await energy_store(hass, entry).async_remove()
