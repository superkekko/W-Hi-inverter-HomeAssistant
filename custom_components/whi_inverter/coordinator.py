"""Polling coordinator."""

from __future__ import annotations

from datetime import datetime, timedelta
import logging
from time import monotonic

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_SCAN_INTERVAL
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import DEFAULT_SCAN_INTERVAL, DOMAIN, POLL_COUNT
from .energy import EnergyMeter, powers
from .modbus import WHiClient, WHiError

_LOGGER = logging.getLogger(__name__)

type WHiConfigEntry = ConfigEntry[WHiCoordinator]

SAVE_DELAY = 60


def energy_store(hass: HomeAssistant, entry: ConfigEntry) -> Store[dict]:
    return Store(hass, 1, f"{DOMAIN}.{entry.entry_id}")


class WHiCoordinator(DataUpdateCoordinator[list[int]]):
    """Read all registers in a single request."""

    def __init__(
        self, hass: HomeAssistant, entry: WHiConfigEntry, client: WHiClient
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(
                seconds=entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
            ),
        )
        self.client = client
        self.store = energy_store(hass, entry)
        self.meter = EnergyMeter()

    async def async_load_energy(self) -> None:
        self.meter = EnergyMeter(await self.store.async_load())
        self.meter.roll(dt_util.now())

    async def async_save_energy(self) -> None:
        await self.store.async_save(self.meter.as_dict())

    @callback
    def async_midnight(self, now: datetime) -> None:
        self.meter.roll(dt_util.now())
        self.async_update_listeners()

    async def _async_update_data(self) -> list[int]:
        try:
            registers = await self.client.read(POLL_COUNT)
        except WHiError as err:
            self.meter.gap()
            raise UpdateFailed(str(err)) from err
        self.meter.add(powers(registers), monotonic(), dt_util.now())
        self.store.async_delay_save(self.meter.as_dict, SAVE_DELAY)
        return registers
