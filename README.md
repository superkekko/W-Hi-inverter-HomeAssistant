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
Solar, battery (+ discharge / - charge), grid (+ import / - export) and home power, battery SoC, grid voltage, PV string voltage and current, and six kWh counters for the Energy dashboard (integrated from power, so approximate).

## Register discovery
Device page → *Download diagnostics* returns holding registers 0-60.

## Trademarks
The Western CO name and logo belong to Western CO. This project is not affiliated with or endorsed by the company, and the MIT license does not cover the logo.
