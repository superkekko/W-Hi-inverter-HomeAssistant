"""Polling coordinator."""

from __future__ import annotations

from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_SCAN_INTERVAL
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DEFAULT_SCAN_INTERVAL, DOMAIN, POLL_COUNT
from .modbus import WHiClient, WHiError

_LOGGER = logging.getLogger(__name__)

type WHiConfigEntry = ConfigEntry[WHiCoordinator]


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

    async def _async_update_data(self) -> list[int]:
        try:
            return await self.client.read(POLL_COUNT)
        except WHiError as err:
            raise UpdateFailed(str(err)) from err
