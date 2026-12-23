<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/superkekko/W-Hi-inverter-HomeAssistant/main/custom_components/whi_inverter/brand/dark_logo@2x.png">
    <img src="https://raw.githubusercontent.com/superkekko/W-Hi-inverter-HomeAssistant/main/custom_components/whi_inverter/brand/logo@2x.png" alt="Western CO" width="340">
  </picture>
</p>

# W-Hi Inverter for Home Assistant

[Italiano](README.it.md)

Local, read-only Modbus TCP integration for Western CO W-Hi hybrid inverters.
Unofficial: the register map was derived by observation.

## Install
1. HACS → Custom repositories → add this repo as *Integration* → install → restart.
2. Remove the `western_co_inverter` block from your `modbus:` YAML and restart, then delete the old `inverter_*` entities so the new ones keep the same entity IDs.
3. Settings → Devices & services → Add integration → *Western CO W-Hi Inverter*.

## Entities
Power (solar, home, battery, grid, plus separate import/export and charge/discharge), battery SoC, grid voltage, PV strings, self-sufficiency (now, today, yesterday, month, year) and kWh counters (lifetime and today for every flow; month and year for home and grid import).

Raw signs: battery + discharge / - charge, grid - import / + export. kWh values are integrated from power, so approximate, and start at zero on install.

## Replacing helpers
Helper names are an example from an Italian setup.

| Helper | Replace with |
|---|---|
| `sensor.potenza_rete_prelievo` | `sensor.inverter_grid_import_power` |
| `sensor.potenza_rete_immisione` | `sensor.inverter_grid_export_power` |
| `sensor.potenza_batteria_in_carica` | `sensor.inverter_battery_charge_power` |
| `sensor.potenza_batteria_in_scarica` | `sensor.inverter_battery_discharge_power` |
| `sensor.potenza_casa` | `sensor.inverter_home_power` |
| `sensor.potenza_solare_istantanea` | `sensor.inverter_solar_power` |
| `sensor.autosufficienza_istantanea` | `sensor.inverter_self_sufficiency` |
| `sensor.autosufficienza_oggi` | `sensor.inverter_self_sufficiency_today` |
| `sensor.autosufficienza_ieri` | `sensor.inverter_self_sufficiency_yesterday` |
| `sensor.autosufficienza_mese_corrente` | `sensor.inverter_self_sufficiency_month` |
| `sensor.autosufficienza_anno_corrente` | `sensor.inverter_self_sufficiency_year` |

Riemann sum helpers can be replaced by the `inverter_*_energy` counters and utility meters by the `_today`, `_month` and `_year` sensors (with a `last_period` attribute). The new counters do not inherit helper history: keep the helpers if you need it.

## Register discovery
Device page → *Download diagnostics* returns holding registers 0-60.

## Trademarks
The Western CO name and logo belong to Western CO. This project is not affiliated with or endorsed by the company, and the MIT license does not cover the logo.
