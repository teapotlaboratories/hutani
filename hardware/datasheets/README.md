# Datasheets

One line per file. Cite as `hardware/datasheets/<file>.pdf` + page/section/table. Carried over from LinkNode on
2026-12-07; add the Hutani parts (ESP32-S3, T5838, BME690, BMV080, AEM10941, storage, HaLow module) as they are chosen.

| File | Part | Notes |
|---|---|---|
| `Heltec_HT-HC01_V2.pdf` | Heltec HT-HC01 V2 HaLow module (MM6108 + FEM) | Power tables 3.2.4.1/3.2.4.2 p.12-13; SDIO; SPI host §4.1, §4.3.2 p.17. VFEM 5 V. |
| `Heltec_HT-HC01_V2_SDIO_reference.pdf` | HT-HC01 V2 SDIO reference circuit | CMD/DATA pull-ups 10k-100k |
| `Hirose_U.FL-R-SMT-1.pdf` | U.FL receptacle | Antenna feeds |
| `Kefa_KF2EDGR-3.81.pdf`, `Kefa_KF2EDGK-3.81.pdf` | 3.81 mm pluggable terminal block header + plug | LinkNode DC input (C441182 + C440858) |
| `JST_PH.pdf`, `JST_XH.pdf` | JST PH 2.0 mm / XH 2.5 mm | LinkNode NTC / battery |
| `XKB_TS-1187A.pdf` | Tactile switch | LinkNode PWR button |
| `AOS_AO3401A.pdf` | P-MOSFET | LinkNode rail switches |
| `TI_TLV62569.pdf` | 2 A buck | LinkNode radio rails; check its quiescent current for a µA design |
| `Microne_ME6211.pdf` | LDO | LinkNode GPS rail |
| `TI_TPS22917.pdf`, `TI_TPS22918.pdf` | Load switches | Considered and dropped on LinkNode; candidates for power-gating sensors |
| `SMAJ_series.pdf` | TVS diodes | Input protection |
| `ePeas_AEM10941_DS_v2.4.pdf` | e-peas AEM10941 solar harvester (DS v2.4, Nov 2026; e-peas.com/documents/AEM10941/DS-AEM10941.pdf, fetched 2026-12-07) | Table 6 p.10-11 (IQ 400/600 nA, LVOUT 20 mA, HVOUT 80 mA ≤ VOVDIS-0.3 V, BATT 4.5 V max); Table 9 p.27 CFG modes; custom mode p.28; TJ -40..85 °C p.9. **Pages 21-30 carry an AEM30940 header (e-peas document defect)**: Table 9 cross-checked against the EVK UG Table 2 p.5 (identical). Rev 1.6 history p.52: unused SET_* pins go to BUCK |
| `ePeas_AEM10941_EVK_UG.pdf` | AEM10941 evaluation board user guide (UG v1.0, 2024) | Table 2 p.5 CFG[2:0] (matches DS Table 9); Table 3 LDO enables |
| `ePeas_AEM10941_AN.pdf` | AEM10941 application note | Not yet read |
| `Espressif_ESP32-S3_DS_v2.2.pdf` | ESP32-S3 series datasheet v2.2 (espressif.com, fetched 2026-12-07) | §4.2.1.4 p.52: the camera input is **8-16-bit DVP only, up to 40 MHz**; no MIPI anywhere in the document. Other figures still to check (U9) |
| `OmniVision_OV2640_DS_v2.2.pdf` | OV2640 2 MP DVP sensor, preliminary DS v2.2 (2007), from dl.espressif.com/dl/schematics/Camera_OV2640.pdf (despite the name, it is the datasheet), fetched 2026-12-07 | Key specs p.1: core 1.3 V ±5 %, analog 2.5-3.0 V, I/O 1.7-3.3 V, standby 900 µA, stable image 0-50 °C, 8-bit compressed output. Table DC p.10: IDDA-A 30/40 mA, IDDA-D 30 (YUV)/45 (JPEG) typ, IDDA-IO 6 mA, IDDS-PWDN 900/2000 µA |
| `OmniVision_OV2640_DS_v1.6.pdf` | OV2640 DS v1.6 (2006), Waveshare copy | Older: core 1.2 V, PWDN 600/1200 µA (Table 6 p.11); operating -30..70 °C p.1. Use v2.2 where they differ |
| `OmniVision_OV2640_HW_AN.pdf` | OV2640 camera module hardware application notes | p.3 module reference (AVDD 2.8 V, DVDD 1.3 V, DOVDD 1.8-3.0 V, PWDN active high, RESETB active low); §3.1 p.6: "power down mode is not supported by OV2640" for power saving, use power-off; power-off sequence p.11 (XCLK low; AVDD → DVDD → DOVDD off; PWDN, RESET low) |
| `OmniVision_OV3660_PB.pdf` | OV3660 3 MP product brief v1.2 (2011) | Core 1.5 V via embedded regulator, analog 2.6-3.0 V, I/O 1.8/2.8 V (no 3.3 V), active 98 mA, standby 20 µA, -20..70 °C junction, DVP, compression. No full datasheet on file |
| `CDA_LIC_3R8_series.pdf` | CDA LIC (3.8 V) lithium-ion capacitor series, spec date 2021-07-05 (from LCSC's datasheet host atta.szlcsc.com, fetched 2026-12-07) | p.1: 3.8 V rated, **2.5 V minimum**, -20..+65 °C at 3.8 V / -20..+85 °C at 3.5 V, 50k cycles. p.2 table: 10-750 F; 72 h leakage 1-5 µA up to 250 F (LIC1620Q3R8257 250 F 16×20 mm 50 mΩ 5 µA; LIC1320Q3R8127 120 F 13×20 mm 3 µA). p.3 cold: 25 °C → -20 °C capacity 343 → 298 mAh, ESR ×5. p.4: UN3508, not DOT/IATA-regulated. **Not found by LCSC search on 2026-12-07** |
| `CDA_LIC_3R8_series_2022.pdf` | CDA LIC (3.8 V) series, spec date 2022-05-17 (atta.szlcsc.com) | Newer copy: same ratings; adds a 6.3×13 size and a `-DT` low-temperature option (p.1). LIC1335Q3R8257 / LIC1620Q3R8257: 250 F, 50 mΩ, 72 h leakage 0.005 mA; LIC1320/LIC1030Q3R8127: 120 F, 95 mΩ, 0.003 mA |
| `Vina_VLC_RS_LIC.pdf` | Vina VLC RS lithium-ion capacitors (Farnell copy) | 3.8 V max, **2.2 V min**, -30..+70 °C (to +85 °C at 3.5 V max / 2.5 V min); 20/40/100/270 F. Availability not checked |
| `LICAP_LC0200-380-ASW.pdf` | LICAP 200 F 3.8 V cell | 2.2 V min, < 14 % voltage drop after 6 months at 25 °C, **-10..+65 °C** (fails the -20 °C target), axial weld tabs |
| `TDK_T5838_DS-000383_v1.2.pdf` | TDK T5838 PDM mic, DS-000383 rev 1.2 (2025-09-04), Farnell copy (farnell.com/datasheets/4761948.pdf); TDK's own site was down 2026-12-08 | VDD 1.62-1.98 V (p.5); VIH 0.65·VDD, VIL 0.35·VDD (p.7 T6); sleep 0.8 µA with CLK off (p.5); **AAD A 20 µA, CLK off**, threshold 60-97.5 dB SPL (p.6 T5); AAD D2 110 µA (p.6); LPM 120 µA (p.6); AAD A setup sequence p.23; config is lost if power is removed (p.21) |
| `Bosch_BME690_DS001_v1.4.pdf` | Bosch BME690, BST-BME690-DS001-04, rev 1.4, May 2025 | VDD 1.71-3.6 V, VDDIO 1.2-3.6 V; sleep 0.11 µA; 4.2 µA at 1 Hz p/h/T; ULP 50 µA; standard gas scan 3.1 mA, 0.14 mAh per scan; -40..+85 °C (p.3) |
| `Bosch_BMV080_DS000_v1.4.pdf` | Bosch BMV080, BST-BMV080-DS000-12, rev 1.4, Aug 2025 | Rails VDDL 3.3 V ±5 %, VDDA/VDDD 2.5-3.3 V, VDDIO 1.2-3.3 V (p.11 T4, p.28 T12); measurement 18.3 + 27.0 + 21.6 + 0.8 mA (p.28 T12); 0.6 mW average at 1 reading/h (p.13 T6); start-up 1.9 s (p.10 T3); +15..+65 °C, 0-95 %RH, no condensation on lens/cover (p.11, p.20); Bosch recommends cutting its supply instead of sleep (p.29); driver supports ESP32-S3, 67 kB ROM / 17 kB RAM (p.35 T15) |
| `MicroCrystal_RV-3028-C7_AppManual_v1.4.pdf` | Micro Crystal RV-3028-C7 application manual rev 1.4, Nov 2021, from microcrystal.com (fetched in real Chrome 2026-12-08); replaces the rev 1.1 SparkFun copy, same figures | IDD 45 nA typ / 60 nA max at 25 °C, 330 nA max over -40..+85 °C (p.97); I²C 400 kHz needs VDD ≥ 2.0 V (p.97); **CLKOUT ships enabled at 32.768 kHz** (p.43); single supply: VBACKUP to VSS through 10 kΩ, BSM = 00 (p.46); INT open-drain (p.9) |
| `TI_TPS63900.pdf` | TI TPS63900 buck-boost, SLVSET3D (Oct 2020) | 1.8-5.5 V in, 75 nA Iq, 60 nA shutdown, > 90 % at 10 µA, > 400 mA at VI ≥ 2.0 V / VO 3.3 V (p.1, p.5). U11 D1 candidate |
| `TI_TPS63802.pdf` | TI TPS63802 buck-boost, SLVSEU9D (Jan 2021) | 2 A at VI ≥ 2.3 V, 11 µA Iq (p.1). U11 D1 alternative |
| `TI_TPS7A02.pdf` | TI TPS7A02 LDO | 25 nA IGND typ / 46 nA max at 25 °C, 3 nA shutdown, 1.5-6.0 V in (p.1, p.6). U11 D2 alternative; camera-rail option |
| `TI_TPS61023.pdf` | TI TPS61023 boost, SLVSF14B (Aug 2020) | 0.5-5.5 V in (1.8 V start-up), 3.7 A valley limit, 0.1 µA shutdown, true disconnect (p.1). U11 5 V FEM rail |
| `TI_TPS61099.pdf` | TI TPS61099 boost, SLVSD88M | 0.8 A min switch peak limit (p.1): too low for the 5 V FEM rail. Ruled out |
| `TI_SN74AXC4T774.pdf` | TI SN74AXC4T774 4-bit translator | ICCA+ICCB ≤ 21 µA max at −40..85 °C, typical not published (p.6). U11 D3 option A |
| `TI_SN74AXC1T45.pdf` | TI SN74AXC1T45 1-bit translator | ICCA+ICCB ≤ 10 µA max at −40..85 °C (p.6); outputs Hi-Z if either VCC < 100 mV (p.1). U11 D3 option B (THSEL) |
| `TI_SN74LV1T34.pdf` | TI SN74LV1T34 single-supply buffer, SCLS743E | ICC ≤ 1 µA at 25 °C, 10 µA over temperature (p.6); 1.8 → 3.3 V up-translation, VIH 1.39 V at 3.3 V VCC (p.6). U11 D3 option B |
| `TI_TXS0104E.pdf` | TI TXS0104E auto-direction translator | 10 kΩ internal pull-ups on both ports (p.20): about 330 µA per line held low. Ruled out |
| `TDK_T5848_DS-000479_v1.0.pdf` | TDK T5848 I2S multi-mode mic, DS-000479 rev 1.0 (2024-03-18, marked preproduction), LCSC copy (datasheet.lcsc.com, productCode C20344623) | VDD 1.62-1.98 V (p.5); sleep 0.8 µA CLK off (p.5); **AAD A 20 µA** (p.6); VIH 0.65·VDD (p.7); THSEL/WAKE as T5838 (p.14); pins WS, LR, GND, WAKE, THSEL, SCK, VDD, SD; SD needs 100 kΩ pull-down (p.10). U15 alternative to T5838 |
| `Abracon_AB18X5_UserGuide.pdf` | Abracon AB18X5 RTC family user's guide, drawing 453570 rev C (2014-09-16), abracon.com | Timekeeping 55 nA typ (XT, external 32.768 kHz crystal) / 14 nA (RC) / 22 nA (auto-calibrated RC) at 3.0 V; max 330 / 220 / 235 nA (p.23). U15 alternative to RV-3028-C7 |
| `Espressif_ESP32-S3-WROOM-1_DS_v1.8.pdf` | ESP32-S3-WROOM-1/1U module datasheet v1.8, espressif.com | VDD33 3.0-3.6 V; **current from the external supply ≥ 0.5 A** (p.27 Table 6-2) |
| `Espressif_ESP32-S3_HW_Design_Guidelines_2026-12-04.pdf` | ESP32-S3 Hardware Design Guidelines, release master, built 2026-12-04, docs.espressif.com | §1.3.2 p.8: 3.3 V supply, **≥ 500 mA**, ESD diode + ≥ 10 µF at the entrance |
| `TI_SLVAEW2_TPS63900_parallel.pdf` | TI application brief SLVAEW2 (Oct 2020), TPS63900 in parallel | Single device **> 900 mA at VI = VO = 3.3 V** (p.1); Fig. 4 p.2: about 0.8 A at VI 2.65 V, 1.05 A at 3.3-3.8 V (typical); parallel needs equal VO setting, no reverse current |
| `TI_TCA9534.pdf` | TI TCA9534 8-bit I2C GPIO expander, Rev. D, LCSC copy | Pins (p.4); standby 0.9 µA typ / 2.2 µA max at 3.6 V (p.7); I/Os inputs at power-on, no internal pull-ups (p.15); address 0x20-0x27 by A2-A0 (p.19 T2); **Output Port register powers up as 0xFF** (p.19 T3, p.20 T5). U17 H-20 |
| `Murata_DFE252012F-1R0M.pdf` | Murata DFE252012F-1R0M 1 µH metal-alloy inductor, spec sheet 2019-09-15, LCSC copy (C435392) | 2.5 × 2.0 × 1.2 mm; Isat 4.7 A (−30 % L), Itemp 3.3 A, DCR 40 mΩ max (p.1). U17 TPS61023 inductor (needs ≥ 2.5 A) |
| `TDK_MLZ1608_catalog.pdf` | TDK MLZ1608 multilayer inductor catalogue, LCSC copy (C194437) | MLZ1608N100LT000: 10 µH, DCR 0.6 Ω max, Isat 60 mA (p.1 table). U17 AEM10941 LBUCK (needs ≥ 50 mA; e-peas BOM part) |
