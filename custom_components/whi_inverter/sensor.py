"""Power, battery, string and energy sensors."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from time import monotonic

from homeassistant.components.sensor import (
    RestoreSensor,
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE,
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfEnergy,
    UnitOfPower,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import WHiConfigEntry, WHiCoordinator


@dataclass(frozen=True, kw_only=True)
class WHiSensorDescription(SensorEntityDescription):
    register: int
    signed: bool = False
    scale: float = 1


@dataclass(frozen=True, kw_only=True)
class WHiEnergyDescription(SensorEntityDescription):
    register: int
    signed: bool = False
    # Which part of the power value is accumulated
    part: Callable[[int], int] = lambda watts: max(watts, 0)


def _power(key: str, register: int, signed: bool = False) -> WHiSensorDescription:
    return WHiSensorDescription(
        key=key,
        register=register,
        signed=signed,
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        state_class=SensorStateClass.MEASUREMENT,
    )


def _voltage(key: str, register: int) -> WHiSensorDescription:
    return WHiSensorDescription(
        key=key,
        register=register,
        scale=0.1,
        device_class=SensorDeviceClass.VOLTAGE,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
    )


def _current(key: str, register: int) -> WHiSensorDescription:
    return WHiSensorDescription(
        key=key,
        register=register,
        scale=0.1,
        device_class=SensorDeviceClass.CURRENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
    )


def _energy(key: str, register: int, signed: bool = False, **kw) -> WHiEnergyDescription:
    return WHiEnergyDescription(
        key=key,
        register=register,
        signed=signed,
        device_class=SensorDeviceClass.ENERGY,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        state_class=SensorStateClass.TOTAL_INCREASING,
        suggested_display_precision=2,
        **kw,
    )


SENSORS = (
    _power("solar_power", 8),
    _power("battery_power", 6, signed=True),  # + discharge, - charge
    _power("grid_power", 14, signed=True),  # + import, - export
    _power("home_power", 22),
    WHiSensorDescription(
        key="battery_soc",
        register=0,
        device_class=SensorDeviceClass.BATTERY,
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    _voltage("ac_grid_voltage", 10),
    _voltage("solar_string_1_voltage", 24),
    _current("solar_string_1_current", 26),
    _voltage("solar_string_2_voltage", 28),
    _current("solar_string_2_current", 30),
)


def _negative(watts: int) -> int:
    return max(-watts, 0)


ENERGY_SENSORS = (
    _energy("solar_energy", 8),
    _energy("home_energy", 22),
    _energy("grid_import_energy", 14, signed=True),
    _energy("grid_export_energy", 14, signed=True, part=_negative),
    _energy("battery_discharge_energy", 6, signed=True),
    _energy("battery_charge_energy", 6, signed=True, part=_negative),
)


def decode(registers: list[int], register: int, signed: bool) -> int:
    value = registers[register]
    return value - 0x10000 if signed and value >= 0x8000 else value


async def async_setup_entry(
    hass: HomeAssistant, entry: WHiConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(
        [WHiSensor(coordinator, desc) for desc in SENSORS]
        + [WHiEnergySensor(coordinator, desc) for desc in ENERGY_SENSORS]
    )


class WHiEntity(CoordinatorEntity[WHiCoordinator]):
    _attr_has_entity_name = True

    def __init__(self, coordinator: WHiCoordinator, description) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        entry_id = coordinator.config_entry.entry_id
        self._attr_translation_key = description.key
        self._attr_unique_id = f"{entry_id}_{description.key}"
        # Same ids as the old YAML setup, whatever the HA language
        self.entity_id = f"sensor.inverter_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry_id)},
            name="Inverter",
            manufacturer="Western CO",
            model="W-Hi",
        )


class WHiSensor(WHiEntity, SensorEntity):
    @property
    def native_value(self) -> float:
        desc = self.entity_description
        value = decode(self.coordinator.data, desc.register, desc.signed)
        return value if desc.scale == 1 else round(value * desc.scale, 1)


class WHiEnergySensor(WHiEntity, RestoreSensor):
    """Energy obtained by integrating a power register."""

    _total: float = 0.0
    _last: tuple[float, int] | None = None

    async def async_added_to_hass(self) -> None:
        if (last := await self.async_get_last_sensor_data()) is not None:
            if last.native_value is not None:
                self._total = float(last.native_value)
        await super().async_added_to_hass()
        self._accumulate()

    @property
    def available(self) -> bool:
        # The total stays valid while the inverter is unreachable
        return True

    @property
    def native_value(self) -> float:
        return round(self._total, 4)

    def _accumulate(self) -> None:
        if not self.coordinator.last_update_success:
            self._last = None  # never integrate across a gap
            return
        desc = self.entity_description
        watts = desc.part(decode(self.coordinator.data, desc.register, desc.signed))
        now = monotonic()
        if self._last is not None:
            then, previous = self._last
            self._total += (previous + watts) / 2 * (now - then) / 3_600_000
        self._last = (now, watts)

    @callback
    def _handle_coordinator_update(self) -> None:
        self._accumulate()
        super()._handle_coordinator_update()
