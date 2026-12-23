"""Minimal read-only Modbus TCP client."""

from __future__ import annotations

import asyncio
import inspect

from pymodbus.client import AsyncModbusTcpClient
from pymodbus.exceptions import ModbusException


class WHiError(Exception):
    """Communication with the inverter failed."""


class WHiClient:
    """Read holding registers, reconnecting when needed."""

    def __init__(self, host: str, port: int, slave: int) -> None:
        self._client = AsyncModbusTcpClient(host, port=port, timeout=3, retries=1)
        params = inspect.signature(self._client.read_holding_registers).parameters
        # pymodbus renamed "slave" to "device_id" in 3.10
        self._unit = {"device_id" if "device_id" in params else "slave": slave}
        self._lock = asyncio.Lock()

    async def read(self, count: int) -> list[int]:
        """Read `count` registers starting at address 0."""
        async with self._lock:
            try:
                if not self._client.connected and not await self._client.connect():
                    raise WHiError("Cannot connect")
                result = await self._client.read_holding_registers(
                    0, count=count, **self._unit
                )
            except (ModbusException, OSError, TimeoutError) as err:
                self._client.close()
                raise WHiError(str(err)) from err
            if result.isError() or len(result.registers) < count:
                self._client.close()
                raise WHiError(f"Invalid response: {result}")
            return result.registers

    def close(self) -> None:
        self._client.close()
