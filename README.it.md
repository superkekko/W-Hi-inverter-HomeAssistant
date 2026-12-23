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
Potenza fotovoltaico, batteria (+ scarica / - carica), rete (+ prelievo / - immissione) e casa, carica batteria, tensione di rete, tensione e corrente delle stringhe, e sei contatori kWh per la dashboard Energia (integrati dalla potenza, quindi approssimati).

## Scoperta registri
Pagina del dispositivo → *Scarica diagnostica*: contiene i registri holding 0-60.

## Marchi
Nome e logo Western CO appartengono a Western CO. Il progetto non è affiliato né approvato dall'azienda, e la licenza MIT non copre il logo.
