# Hutani leaf node: firmware rules from the schematic

The board-1 schematic (U17) relies on firmware for these rules. Each one either prevents a back-powered part or a sleep
current that the hardware cannot block, or makes up for a hardware limit. Started 2026-12-09 from the U17.6 review.
Datasheets are in `hardware/datasheets/`.

## Every boot

| Rule | Why | Source |
|---|---|---|
| Write the TCA9534 output register to 0x00 **before** setting the configuration register (P0-P3, P5 outputs). Do it on every boot: the expander has no reset pin. | The output register powers up as 0xFF, so a pin turned into an output first would drive high. | `TI_TCA9534.pdf` p.19-20 |
| Read VLIC_SENSE (IO1) on every wake. VLIC = reading / 0.338 (R208 10M, R209 5.1M). | Gives the LIC voltage for the energy policy and the low-storage backup below. | sheet 2 |
| Re-arm the T5848 wake settings (THSEL one-wire write) after every power cycle of VCC1V8. | The mic loses its wake configuration when power is removed. | `TDK_T5848_DS-000479_v1.0.pdf` p.19 |

## Before deep sleep

| Rule | Why | Source |
|---|---|---|
| Turn off the S3 internal pull-ups and pull-downs on IO6 (MIC_SD), IO7 (MIC_SCK), IO14 (MIC_WS) and IO15 (MIC_THSEL). | The 100k pull-downs R701-R703 hold the shifter inputs low; an internal pull-up would fight them and the mic would see a level. | `TDK_T5848_DS-000479_v1.0.pdf` p.29 |
| AB1805 alarm on nIRQ in **pulsed** mode (Control2 OUT1S = 11), or clear the alarm flag on every wake. | The default level mode holds nIRQ low until the flag is cleared, so R801 (100k to 3.3 V) draws 33 µA all the time. | `Abracon_AB18X5_UserGuide.pdf` p.73 T58 |
| Ignore a wake on IO2 that has no alarm flag set. | Guards against a glitch on RTC_IRQ. | sheet 8 |
| Debounce MIC_WAKE: after a mic wake, wait for WAKE to fall before sleeping again. | WAKE stays high while the sound is over the threshold, which would re-wake the S3 at once. | `TDK_T5848_DS-000479_v1.0.pdf` p.19 |

## Switched rails (camera, BMV080, HaLow)

| Rule | Why | Source |
|---|---|---|
| **Camera:** before CAM_EN goes low, stop XCLK (IO18) and drive it low, then set every camera pin (D0-D7, VSYNC, HREF, PCLK) as an input with no pull-up, or drive it low. | The S3 pull-ups and a running XCLK back-power the unpowered OV2640 through its input protection. OmniVision's sequence stops XCLK first, then removes the rails. | `OmniVision_OV2640_HW_AN.pdf` p.11 |
| **HaLow:** before HL_EN (expander P3) goes low, drive HALOW_RESET_N (P5) low, then set the SPI lines (IO10-IO13), HALOW_WAKE (IO8) and HALOW_BUSY/IRQ (IO9, IO5) as inputs with no pull-up, or drive them low. To start the module: HL_EN high, wait for VCC3V3_HL to ramp, then release RESET_N. | Any line driven high would back-power the module through its I/O. The pull-ups R602-R606 sit on VCC3V3_HL, so with the switch off they pull to 0 V. | `Heltec_HT-HC01_V2.pdf` p.18 §4.3.4 |
| **HaLow FEM:** FEM_EN (P0) high whenever the radio listens or sends, low otherwise. | The LNA runs from VCC5V0_FEM as well as the PA (17 mA while listening). | `Heltec_HT-HC01_V2.pdf` p.13 T3.2.4.2 |
| **BMV080:** PM_EN (P1) high only for a reading; the BSS138DW isolates the I2C bus while it is off. Read only when the temperature is +15 to +65 °C. | Rated range; no condensation. | `Bosch_BMV080_DS000_v1.4.pdf` (operating conditions) |

## Energy policy

| Rule | Why | Source |
|---|---|---|
| Below about 2.75 V on VLIC, save state to flash and stop optional work. | The AEM cuts the storage off at VOVDIS 2.65 V; the STATUS[1] warning on IO3 has only about 0.15 V of margin above the S3 input threshold, so firmware keeps its own backup (H-31). | `ePeas_AEM10941_DS_v2.4.pdf` p.8 T2; `Espressif_ESP32-S3_DS_v2.2.pdf` p.65 T5-4 |
| When cold (below about 0 °C from the BME690) and VLIC is low, defer HaLow TX at 27 dBm. | The LIC's ESR rises in the cold; a 1 A TX pulse could pull VLIC to VOVDIS. Board 1 measures the sag. | `CDA_LIC_3R8_series_2022.pdf` p.1-2 |
| Full photos and BMV080 readings only when storage is near full; thumbnails, alerts and batches always. | Energy model, `docs/power-budget.md`. | `docs/calc/energy_model.py` |
