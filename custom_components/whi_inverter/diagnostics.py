"""Diagnostics: raw register dump, useful to map unknown registers."""

from __future__ import annotations

from homeassistant.core import HomeAssistant

from .const import DUMP_COUNT
from .coordinator import WHiConfigEntry
from .modbus import WHiError


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: WHiConfigEntry
) -> dict:
    try:
        registers = await entry.runtime_data.client.read(DUMP_COUNT)
    except WHiError as err:
        return {"error": str(err)}
    return {"holding_registers": dict(enumerate(registers))}
