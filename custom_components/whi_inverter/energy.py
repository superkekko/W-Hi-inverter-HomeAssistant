"""Derived values and energy counters integrated from the power registers."""

from __future__ import annotations

from datetime import datetime, timedelta

# Longest interval between two readings that is still integrated (seconds)
MAX_GAP = 900

PERIODS = ("day", "month", "year")


def signed(value: int) -> int:
    return value - 0x10000 if value >= 0x8000 else value


def powers(registers: list[int]) -> dict[str, int]:
    """Split the power registers into one positive value per energy flow."""
    battery = signed(registers[6])  # + charge, - discharge
    grid = signed(registers[14])  # - import, + export
    return {
        "solar": registers[8],
        "home": registers[22],
        "grid_import": max(-grid, 0),
        "grid_export": max(grid, 0),
        "battery_discharge": max(-battery, 0),
        "battery_charge": max(battery, 0),
    }


def period_id(period: str, when: datetime) -> str:
    return when.strftime({"day": "%Y-%m-%d", "month": "%Y-%m", "year": "%Y"}[period])


def previous_id(period: str, when: datetime) -> str:
    if period == "day":
        return period_id(period, when - timedelta(days=1))
    if period == "month":
        return period_id(period, when.replace(day=1) - timedelta(days=1))
    return str(when.year - 1)


def self_sufficiency(grid_import: float, home: float) -> float | None:
    """Share of the home consumption that did not come from the grid."""
    if home <= 0:
        return None
    return round(min(max(1 - grid_import / home, 0), 1) * 100, 1)


class EnergyMeter:
    """Lifetime, daily, monthly and yearly kWh for every flow."""

    def __init__(self, data: dict | None = None) -> None:
        data = data or {}
        self.total: dict[str, float] = data.get("total", {})
        self.periods: dict[str, dict] = data.get("periods", {})
        self._last: tuple[float, dict[str, int]] | None = None

    def as_dict(self) -> dict:
        return {"total": self.total, "periods": self.periods}

    def roll(self, when: datetime) -> None:
        """Start new periods, keeping the values of the one just ended."""
        for period in PERIODS:
            current = period_id(period, when)
            stored = self.periods.get(period)
            if stored and stored["id"] == current:
                continue
            last = None
            if stored and stored["id"] == previous_id(period, when):
                last = stored["values"]
            self.periods[period] = {"id": current, "values": {}, "last": last}

    def add(self, watts: dict[str, int], now: float, when: datetime) -> None:
        self.roll(when)
        if self._last and 0 < now - self._last[0] <= MAX_GAP:
            then, previous = self._last
            for flow, value in watts.items():
                kwh = (previous[flow] + value) / 2 * (now - then) / 3_600_000
                self.total[flow] = self.total.get(flow, 0) + kwh
                for period in PERIODS:
                    values = self.periods[period]["values"]
                    values[flow] = values.get(flow, 0) + kwh
        self._last = (now, watts)

    def gap(self) -> None:
        """Never integrate across a communication failure."""
        self._last = None

    def value(self, flow: str, period: str | None = None) -> float:
        if period is None:
            return self.total.get(flow, 0.0)
        return self.periods.get(period, {}).get("values", {}).get(flow, 0.0)

    def last(self, flow: str, period: str) -> float | None:
        values = self.periods.get(period, {}).get("last")
        return None if values is None else values.get(flow, 0.0)
