<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/superkekko/W-Hi-inverter-HomeAssistant/main/custom_components/whi_inverter/brand/dark_logo@2x.png">
    <img src="https://raw.githubusercontent.com/superkekko/W-Hi-inverter-HomeAssistant/main/custom_components/whi_inverter/brand/logo@2x.png" alt="Western CO" width="340">
  </picture>
</p>

# Inverter W-Hi per Home Assistant

[English](README.md)

Integrazione locale in sola lettura (Modbus TCP) per inverter ibridi Western CO W-Hi.
Non ufficiale: la mappa dei registri è ricavata per osservazione.

## Installazione
1. HACS → Repository personalizzati → aggiungi questo repo come *Integrazione* → installa → riavvia.
2. Togli il blocco `western_co_inverter` dal tuo `modbus:` e riavvia, poi elimina le vecchie entità `inverter_*` così le nuove mantengono gli stessi ID.
3. Impostazioni → Dispositivi e servizi → Aggiungi integrazione → *Western CO W-Hi Inverter*.

## Entità
Potenze (fotovoltaico, casa, batteria, rete, più prelievo/immissione e carica/scarica separati), carica batteria, tensione di rete, stringhe, autosufficienza (istantanea, oggi, ieri, mese, anno) e contatori kWh (totale e giornaliero per ogni flusso; mese e anno per casa e prelievo).

Segni grezzi: batteria + carica / - scarica, rete - prelievo / + immissione. I kWh sono integrati dalla potenza, quindi approssimati, e partono da zero all'installazione.

## Sostituire gli helper

| Helper | Sostituito da |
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

Gli helper "somma di Riemann" si possono sostituire con i contatori `inverter_*_energy` e gli Utility Meter con i sensori `_today`, `_month` e `_year` (con attributo `last_period`). I nuovi contatori non ereditano lo storico degli helper: se ti serve, tienili.

## Scoperta registri
Pagina del dispositivo → *Scarica diagnostica*: contiene i registri holding 0-60.

## Marchi
Nome e logo Western CO appartengono a Western CO. Il progetto non è affiliato né approvato dall'azienda, e la licenza MIT non copre il logo.
