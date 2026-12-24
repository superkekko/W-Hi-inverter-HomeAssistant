"""Inverter, derived and energy sensors."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.sensor import (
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
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import WHiConfigEntry, WHiCoordinator
from .energy import powers, self_sufficiency, signed


@dataclass(frozen=True, kw_only=True)
class WHiSensorDescription(SensorEntityDescription):
    value: Callable[[WHiCoordinator], float | None]
    # Attributes besides the state, e.g. the previous period
    attributes: Callable[[WHiCoordinator], dict] | None = None
    # Counters stay readable while the inverter is unreachable
    always_available: bool = False


def _raw(register: int, is_signed: bool = False, scale: float = 1):
    def value(coordinator: WHiCoordinator) -> float:
        raw = coordinator.data[register]
        raw = signed(raw) if is_signed else raw
        return raw if scale == 1 else round(raw * scale, 1)

    return value


def _flow(flow: str):
    return lambda coordinator: powers(coordinator.data)[flow]


def _power(key: str, value) -> WHiSensorDescription:
    return WHiSensorDescription(
        key=key,
        value=value,
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        state_class=SensorStateClass.MEASUREMENT,
    )


def _measure(key, register, device_class, unit) -> WHiSensorDescription:
    return WHiSensorDescription(
        key=key,
        value=_raw(register, scale=0.1),
        device_class=device_class,
        native_unit_of_measurement=unit,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
    )


def _percent(key, value, **kw) -> WHiSensorDescription:
    return WHiSensorDescription(
        key=key,
        value=value,
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        **kw,
    )


def _energy(key: str, flow: str, period: str | None = None) -> WHiSensorDescription:
    def attributes(coordinator: WHiCoordinator) -> dict:
        last = coordinator.meter.last(flow, period)
        return {"last_period": None if last is None else round(last, 3)}

    return WHiSensorDescription(
        key=key,
        value=lambda c: round(c.meter.value(flow, period), 4),
        attributes=attributes if period else None,
        always_available=True,
        device_class=SensorDeviceClass.ENERGY,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        state_class=SensorStateClass.TOTAL_INCREASING,
        suggested_display_precision=2,
    )


def _sufficiency(key: str, period: str, last: bool = False) -> WHiSensorDescription:
    def value(coordinator: WHiCoordinator) -> float | None:
        meter = coordinator.meter
        if not last:
            return self_sufficiency(
                meter.value("grid_import", period), meter.value("home", period)
            )
        home = meter.last("home", period)
        if home is None:
            return None
        return self_sufficiency(meter.last("grid_import", period), home)

    return _percent(key, value, always_available=True)


def _instant_sufficiency(coordinator: WHiCoordinator) -> int:
    solar, home = coordinator.data[8], coordinator.data[22]
    if home <= 0:
        return 100 if solar > 0 else 0
    return min(round(solar / home * 100), 100)


FLOWS = (
    "solar",
    "home",
    "grid_import",
    "grid_export",
    "battery_discharge",
    "battery_charge",
)

SENSORS = (
    _power("solar_power", _raw(8)),
    _power("battery_power", _raw(6, is_signed=True)),  # + charge, - discharge
    _power("grid_power", _raw(14, is_signed=True)),  # - import, + export
    _power("home_power", _raw(22)),
    _power("grid_import_power", _flow("grid_import")),
    _power("grid_export_power", _flow("grid_export")),
    _power("battery_charge_power", _flow("battery_charge")),
    _power("battery_discharge_power", _flow("battery_discharge")),
    _percent("battery_soc", _raw(0), device_class=SensorDeviceClass.BATTERY),
    _measure(
        "ac_grid_voltage", 10, SensorDeviceClass.VOLTAGE, UnitOfElectricPotential.VOLT
    ),
    *(
        _measure(f"solar_string_{n}_{kind}", register, device_class, unit)
        for n, kind, register, device_class, unit in (
            (1, "voltage", 24, SensorDeviceClass.VOLTAGE, UnitOfElectricPotential.VOLT),
            (1, "current", 26, SensorDeviceClass.CURRENT, UnitOfElectricCurrent.AMPERE),
            (2, "voltage", 28, SensorDeviceClass.VOLTAGE, UnitOfElectricPotential.VOLT),
            (2, "current", 30, SensorDeviceClass.CURRENT, UnitOfElectricCurrent.AMPERE),
        )
    ),
    _percent("self_sufficiency", _instant_sufficiency),
    _sufficiency("self_sufficiency_today", "day"),
    _sufficiency("self_sufficiency_yesterday", "day", last=True),
    _sufficiency("self_sufficiency_month", "month"),
    _sufficiency("self_sufficiency_year", "year"),
    *(_energy(f"{flow}_energy", flow) for flow in FLOWS),
    *(_energy(f"{flow}_energy_today", flow, "day") for flow in FLOWS),
    *(
        _energy(f"{flow}_energy_{period}", flow, period)
        for flow in ("home", "grid_import")
        for period in ("month", "year")
    ),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: WHiConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities(WHiSensor(entry.runtime_data, desc) for desc in SENSORS)


class WHiSensor(CoordinatorEntity[WHiCoordinator], SensorEntity):
    _attr_has_entity_name = True
    entity_description: WHiSensorDescription

    def __init__(
        self, coordinator: WHiCoordinator, description: WHiSensorDescription
    ) -> None:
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

    @property
    def available(self) -> bool:
        return self.entity_description.always_available or super().available

    @property
    def native_value(self) -> float | None:
        return self.entity_description.value(self.coordinator)

    @property
    def extra_state_attributes(self) -> dict | None:
        if (attributes := self.entity_description.attributes) is None:
            return None
        return attributes(self.coordinator)
