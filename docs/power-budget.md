# Hutani leaf-node power budget (U10)

Model: `docs/calc/energy_model.py` (run `python3 docs/calc/energy_model.py`). Started 2026-12-08.
- All energies are referred to the storage capacitor, in J per day (1 mWh = 3.6 J).
- **DS** = a datasheet in `hardware/datasheets/`; **EST** = an estimate, to be replaced by a chosen part (U11) or a
  board-1 measurement.
- Nothing here is measured yet.

## Inputs (owner-accepted 2026-12-08, `docs/requirements.md` E-1…E-7)

- **20 wakes a day.** Each: 3 s awake at 240 MHz for capture and classification (EST).
- **2 alerts a day,** 300 B each (EST).
- **5 photos a day,** daylight only.
  - Each: 1.5 s of camera on (EST), then a 5 kB thumbnail.
  - An 80 kB full JPEG (EST) only when storage is high.
- **8 BMV080 readings a day,** only when ≥ 15 °C and storage is near full.
- **BME690:** p/h/T every 15 min (96 a day); one standard gas scan an hour (24 a day).
- **6 batch uploads a day,** 2 kB each (EST).
- **Panel:** 10 × 10 cm poly-Si. Light:
  - typical day 100 Wh/m²;
  - worst day 15 Wh/m² (EST, framed by `docs/forest-node-feasibility.md` lines 56-57, 225).
- **Storage:** CDA LIC1335Q3R8257, 250 F, used from 3.8 to 2.5 V (H-3).
- **Radio:** budgeted at 27 dBm, MCS0, 1 MHz. Heltec publishes no current table below 23 dBm (DS p.12), so this is
  the worst case.

## Figures used

| Item | Value | Source |
|---|---|---|
| ESP32-S3 deep sleep, RTC peripherals on | 8 µA | `Espressif_ESP32-S3_DS_v2.2.pdf` p.68 T5-10 |
| ESP32-S3 240 / 80 MHz, dual core running | 66.2 / 33.1 mA | same, p.67 |
| T5838 AAD A (clock off) / low-power mode | 20 µA / 120 µA | `TDK_T5838_DS-000383_v1.2.pdf` p.6 T5, T3 |
| BME690 sleep; standard gas scan | 0.11 µA; 3.1 mA for 10.8 s | `Bosch_BME690_DS001_v1.4.pdf` p.3 |
| BMV080 per reading | 2.2 J (0.6 mW × 3600 s) | `Bosch_BMV080_DS000_v1.4.pdf` p.13 T6 (EST: duty-mode figure applied to a power-cut reading) |
| RV-3028-C7 timekeeping | 45 nA | `MicroCrystal_RV-3028-C7_AppManual_v1.4.pdf` p.97 |
| HT-HC01 hibernate (VBAT) | 0.05 µA | `Heltec_HT-HC01_V2.pdf` p.14 T3.2.4.3 |
| HT-HC01 listen, 1 MHz | 26 mA VBAT + 17 mA VFEM (LNA) | same, p.13 T3.2.4.2 |
| HT-HC01 TX, MCS0 27 dBm, 1 MHz | 45 mA VBAT + 390 mA VFEM | same, p.12 T3.2.4.1 |
| MCS0 1 MHz PHY rate | 333 kbit/s (150 kbit/s effective, EST) | same, p.14 T3.3.1 |
| OV2640 active, UXGA compressed | 140 mW | `OmniVision_OV2640_DS_v2.2.pdf` p.1 |
| AEM10941 quiescent | 0.6 µA | `ePeas_AEM10941_DS_v2.4.pdf` p.17 |
| AEM10941 boost efficiency, 0.1-1 mA in | 85 % (85-90 % on the curve) | same, p.14 Fig. 3 |
| LIC leakage (72 h) | 5 µA | `CDA_LIC_3R8_series_2022.pdf` p.2 |
| Capacitance tolerance / cold | −20 % / ±50 % at −20 °C | same, p.1 |
| 3.3 V converter | 90 % active, 80 % at sleep load, 1 µA Iq | EST, part chosen in U11 |
| 1.8 V (AEM LVOUT) at 20 µA | 60 % | EST, DS p.19 Fig. 10 still to read |
| 5 V VFEM boost, on only while sending | 85 % | EST, part chosen in U11 |
| Level shifters, pull-ups, switch leakage | 2 µA | EST |
| PV efficiency × low-light/MPPT derate | 15 % × 0.8 | EST |

## Results (model run 2026-12-08)

- **Daily use:**
  - **136 J (38 mWh)** with full photos;
  - **81 J (22.5 mWh)** with thumbnails only.
  - Both are inside the review's 30-60 mWh (`docs/forest-node-feasibility.md` line 16).
- **Largest shares (full photos):**
  - photos 49 %. One 80 kB upload is 12 J, of which 10.5 J is 4.3 s of TX at 27 dBm.
  - BMV080 22 %.
  - Chainsaw wakes 11 %.
  - Idle 8 %.
- **Idle: 10.4 J a day, about 38 µA average.** The mic's AAD (20 µA at 1.8 V through an assumed 60 % path) is the
  largest part, then the S3's 8 µA and the LIC leakage.
- **Harvest:**
  - typical day 367 J (102 mWh), about 2.7× the full-photo day;
  - worst day 55 J (15 mWh). That covers idle with 45 J left, enough for wakes, uploads and thumbnails, but not BMV080
    readings or full photos.
- **Autonomy with no sun:**

  | Storage case | Usable | Full photos | Thumbnails only | Idle only |
  |---|---|---|---|---|
  | 250 F nominal | 1024 J | 7.5 d | 12.7 d | 98 d |
  | 200 F (−20 % tolerance) | 819 J | 6.0 d | 10.1 d | 78 d |
  | 125 F (−20 °C, −50 %) | 512 J | 3.8 d | 6.3 d | 49 d |

- **H-3 check:** 250 F meets the 3-day target in every case, including cold. A 120 F part would give 3.6 days nominal
  but 1.8 days in the cold, so **250 F is confirmed**.
- **Sensitivity:** a 10 s HaLow connection instead of 3 s raises the full-photo day from 136 J to 165 J. Connection time is
  the biggest unknown; measure it on board 1.

## What this means for the design

1. **The radio's TX power mostly matters for photo uploads.** The model can't scale below 23 dBm without measured
   FEM current. Measure TX current at 14, 17, 21 and 27 dBm on board 1 before fixing R-1's level.
2. **The mic path dominates idle.** A low-Iq 1.8 V path (or an LDO from 3.3 V, 1.8/3.3 = 55 %) matters more than
   any other sleep item. Pick it in U11.
3. **Firmware energy policy:** BMV080 readings and full photos only above a storage threshold. Thumbnails, alerts
   and batches always. Thresholds are set from these numbers.
4. **The 5 V FEM boost must be switched off** except while sending. Left on, its quiescent current would be
   another idle term.
5. **Board 1 needs µA measurement per rail** (project rules), to replace every EST above.

## Revision 2026-12-08 (U11/U15 part choices)

- Mic is now the T5848 (H-15). Same 20 µA AAD-A as the T5838 (`TDK_T5848_DS-000479_v1.0.pdf` p.6).
- RTC is now the AB1805 (H-16): 55 nA in XT mode (`Abracon_AB18X5_UserGuide.pdf` p.23).
- Level shifting is now counted at its limit: 4× SN74LV1T34 at 1 µA max each, 25 °C (`TI_SN74LV1T34.pdf` p.6).
- **Model result:**
  - idle 11.5 J/day, **about 42 µA**;
  - full-photo day 137 J (38.1 mWh);
  - autonomy 7.5 days nominal, **3.7 days at −20 °C**, so the 3-day target still holds.

## Revision 2026-12-08 (U16)

- **Storage window** is now 3.70 → 2.65 V (H-18), no longer 3.8 → 2.5 V. The AEM divider adds 77 nA.
- **Result:**
  - usable 833 J;
  - autonomy 6.1 days nominal, **3.0 days at −20 °C** (full photos), 5.1 days at −20 °C with thumbnails only;
  - idle about 42.5 µA.
- **E-7 (3 days) is just met in the cold case.** Firmware should drop to thumbnails when storage is low.

## Revision 2026-12-09 (U17.6 schematic review)

The review listed sleep consumers that the model had lumped into a 2 µA "misc" estimate or left out. Each is now its
own line:

| Item | Value | Source |
|---|---|---|
| TCA9534 standby, outputs low | 0.9 µA typ, 4 µA max | `TI_TCA9534.pdf` p.7 |
| 5× SN74LV1T34 (H-21 added the fifth) | 1 µA max each at 25 °C; 10 µA each over −40 to 125 °C | `TI_SN74LV1T34.pdf` p.6 |
| HaLow module | off via the U305 switch (H-32), no longer 0.05 µA hibernate | `TI_TPS22917.pdf` p.6: ISD 10 nA typ, 100 nA max per switch |
| VLIC_SENSE divider R208 + R209 (10M + 5.1M) | 0.21 µA at 3.15 V | Ohm's law |
| R303 10M on STATUS[0] (high = BATT) | 0.32 µA at 3.15 V | `ePeas_AEM10941_DS_v2.4.pdf` p.8 T2 |
| TPS61023 shutdown | 0.1 µA | `TI_TPS61023.pdf` p.1 |
| Remaining board and capacitor leakage | 0.5 µA | EST (was 2 µA "misc") |

- The new 100k pull-downs (R306, R309-R312, R504-R506, R701-R703) carry no current in sleep, because the pins they
  hold are low. The 3.3k I2C pull-ups idle high and carry none either.
- **Result:**
  - idle 12.3 J/day, **about 45 µA** (was 42.5 µA);
  - full-photo day 138 J (38.3 mWh);
  - autonomy 6.0 days nominal, **3.0 days at −20 °C** (full photos), 5.0 days at −20 °C with thumbnails only.
- **Worst case, not modelled:** the TCA9534 at 4 µA and the shifters at their −40 to 125 °C limit would add about
  48 µA at 3.3 V. The node is rated to +65 °C (H-6), so the shifter line is pessimistic. Board 1 measures the 3.3 V
  and 1.8 V sleep currents through R301 and R205 and settles it.
