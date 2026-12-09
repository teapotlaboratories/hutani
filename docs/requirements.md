# Hutani product requirements

Owner: Teapot Laboratories. Status: draft, started 2026-12-07. Each requirement has an ID so that design notes,
TODOs and reviews can refer to it. **Source** says where it came from.
- Q-1…Q-8 record the owner's answers to the open questions U1…U8 (`docs/todo.md`). Each settled answer becomes a
  requirement with its own ID that points back to its Q-.
- LinkNode's requirement IDs are background only.
- The starting record is `docs/forest-node-feasibility.md` (2026-12-07).

## 1. Product goals

| ID | Requirement | Source |
|---|---|---|
| G-1 | **As low-power as possible first, then as cheap as possible per node.** Judge each part by power first, then by unit cost. (This reverses LinkNode's order of cost first.) | Owner, 2026-12-07 (Q-1) |

| G-2 | Quantities: **10 leaf boards** for board 1 and **100** for a pilot. The price target per leaf (and per relay) is set after U11 shows live LCSC prices. | Owner, 2026-12-07 (Q-8), accepting the proposed figures |

## 2. Network

| ID | Requirement | Source |
|---|---|---|
| N-1 | The leaf node is designed first. Relays and the gateway come after the leaf is measured. | Owner, 2026-12-07 (Q-4) |
| N-2 | Network: rimba (github.com/teapotlaboratories/rimba), store-carry-forward BPv7 bundles over 802.11ah. The leaf only sends and stores data until a relay takes it; relaying runs on powered relays only. rimba is a draft with no licence, so treat it as a research base. | Owner, 2026-12-07 (Q-4) |

## 3. Manufacturing and project defaults

| ID | Requirement | Source |
|---|---|---|
| M-1 | Fab: PCBWay, default stack-up, no impedance control, cheapest standard process (`docs/pcbway.md`). | Owner, 2026-12-07 (Q-1) |
| M-2 | Parts from LCSC: every BOM line carries an LCSC part number (`LCSC` field). A non-LCSC part needs a stated reason. | Owner, 2026-12-07 (Q-1) |
| M-3 | No via-in-pad filling. Use standard tented vias, and list any in-pad vias in the fab README. | Owner, 2026-12-07 (Q-1) |
| M-4 | Title blocks: company "Teapot Laboratories", rev "1". | Owner, 2026-12-07 (Q-1) |
| M-5 | KiCad 10 project `hardware/kicad/hutani.kicad_pro`; project library nickname `hutani` in `hardware/kicad/library/`. | Owner, 2026-12-07 (Q-1) |

## 4. Hardware

| ID | Requirement | Source |
|---|---|---|
| H-1 | HaLow radio on the leaf node: Heltec HT-HC01 V2 (MM6108 + FEM), the part LinkNode already checked, run at **reduced TX power** (below LinkNode's 27 dBm). The exact power level is still open. The 5 V VFEM rail stays (`hardware/datasheets/Heltec_HT-HC01_V2.pdf` Tables 3.2.4.1/3.2.4.2 p.12-13). Use board config `bcf_mf08551.bin`. It is not an LCSC part: it is consigned, as on LinkNode (M-2 reason). | Owner, 2026-12-07 (Q-3) |
| H-2 | HaLow host bus: SPI from the ESP32-S3 to the HT-HC01 V2 (`Heltec_HT-HC01_V2.pdf` §4.1, §4.3.2 p.17). **Confirmed 2026-12-07:** Morse Micro's ESP-IDF port github.com/MorseMicro/mm-iot-esp32, tag 2.10.4 (96d9bf43616347e39789081e877ba5224f6bff8d), drives the chip over SPI only (`framework/mm_shims/mmhal_wlan.c:79-93`, `spi_bus_initialize(SPI2_HOST…)`); its porting tool log shows "Put MM chip into SPI mode" (README.md); the examples ship `sdkconfig.defaults.esp32s3`. Caveats: it is an "alpha port" (README.md:6-14) and the repo has no licence; BCF and firmware selection are in Kconfig (README.md:52-78). | Owner, 2026-12-07 (Q-3); vendor repo |
| H-3 | Energy storage: a lithium-ion capacitor, **CDA LIC1335Q3R8257**: 250 F, 3.8 V rated, 2.5 V minimum, 13 × 36.5 mm radial, 50 mΩ, 72 h leakage 0.005 mA, -20 to +65 °C at 3.8 V and +85 °C at 3.5 V (`hardware/datasheets/CDA_LIC_3R8_series_2022.pdf` p.1-2). About 1,020 J in the 3.8-2.5 V window (estimate). Sourced from DigiKey (4688-LIC1335Q3R8257-ND; 601 in stock, $5.84 each at 50, read 2026-12-07 through a page summary, so re-check before ordering). Non-LCSC reason (M-2): LCSC search does not list it. The size is checked against U10. Set the AEM10941 thresholds to keep the capacitor inside 3.8-2.5 V (custom mode, DS p.28). | Owner, 2026-12-07 (Q-5, U14) |
| H-4 | Board 1 carries every block. **Core:** ESP32-S3, TDK T5838 wake mic (1.8 V, level-shifted), Bosch BME690. **Options, all fitted:** an RV-3028-C7 real-time clock (rimba reference); a camera connector (daylight photos); and a Bosch BMV080. | Owner, 2026-12-07 (Q-6) |
| H-8 | The **BMV080 and the camera each sit behind their own power switch**. Each is fully off by default and powered only to capture when needed (a reading or a photo on demand). They have no sleep mode in the budget. Off parts must not be back-powered through their I/O. | Owner, 2026-12-07 (follow-up to Q-6) |
| H-5 | BMV080 limits, **checked 2026-12-08** against `hardware/datasheets/Bosch_BMV080_DS000_v1.4.pdf`: rated +15 to +65 °C and 0-95 % RH, no condensation on the lens or cover (p.11 Table 4, p.20). Rails: VDDL 3.3 V ±5 %, VDDA/VDDD 2.5-3.3 V, VDDIO 1.2-3.3 V (p.28 Table 12). About 68 mA while measuring, start-up 1.9 s, 0.6 mW average at 1 reading/h (p.10, p.13). Firmware skips a reading when storage is low or the night is cold or damp. Power is cut between captures (H-8; Bosch suggests the same, p.29). | Feasibility review 2026-12-07, applied by owner's Q-6; datasheet check 2026-12-08 |
| H-6 | **Product target:** IP67 enclosure, rated −20 to +65 °C with condensing humidity (Dryad WF-4P level, dryad.net/wildfiresensor, read 2026-12-07); tree or pole mount. The BMV080 gets a membrane-vented window protected from condensation. | Owner, 2026-12-07 (Q-7) |
| H-7 | **Initial work:** a 3D-printed resin enclosure for board 1. The board outline, connector positions, panel and antenna mounting must still suit the IP67 target in H-6. | Owner, 2026-12-07 (Q-7) |
| H-9 | Camera: **OmniVision OV2640** 2 MP DVP module, 24-pin 0.5 mm FPC, fixed focus, daylight lens (not the 850 nm night-vision variants). Supply AVDD 2.8 V, DVDD 1.3 V, DOVDD 3.3 V (`hardware/datasheets/OmniVision_OV2640_DS_v2.2.pdf` p.1, p.10). Use on-chip JPEG. Power down by cutting the supply (H-8), never by PWDN, which draws 900 µA typical (`OmniVision_OV2640_HW_AN.pdf` §3.1 p.6). Follow the power-off sequence on p.11. Sourced from AliExpress (e.g. aliexpress.us/item/1005012253252558.html, read 2026-12-07); non-LCSC reason (M-2): an off-board FPC module chosen by the owner. **To verify:** the module's 24-pin pinout, whether it has on-module regulators, and IR-cut. | Owner, 2026-12-07 (U13) |
| H-10 | 3.3 V rail: **TI TPS63900** buck-boost from the LIC: 75 nA Iq, > 90 % at 10 µA, > 400 mA out at VI ≥ 2.0 V (`hardware/datasheets/TI_TPS63900.pdf` p.1, p.5). LCSC C1518762 (13,707 in stock, $0.6635 at 100, read 2026-12-08). Check the 400 mA limit against Espressif's ESP32-S3 module supply guideline before the schematic. | Owner, 2026-12-08 (U11 D1) |
| H-11 | Mic 1.8 V rail: the **AEM10941 LVOUT** (1.8 V), always on. About 63-68 % from storage at 100 µA (`ePeas_AEM10941_DS_v2.4.pdf` p.19 Fig. 10); turning the LDOs on raises AEM Iq from 400 to 600 nA (p.17). Measure the efficiency at 20 µA on board 1. | Owner, 2026-12-08 (U11 D2) |
| H-12 | Mic level shifting: **3× SN74LV1T34** (WAKE and DATA up at VCC 3.3 V, CLK down at VCC 1.8 V; ICC ≤ 1 µA at 25 °C, `TI_SN74LV1T34.pdf` p.6) plus **1× SN74AXC1T45** for THSEL, powered only while the MCU is awake (outputs Hi-Z when unpowered, `TI_SN74AXC1T45.pdf` p.1), with a pull-down on THSEL. LCSC C100024, C2677376. TXS0104E is excluded (10 kΩ internal pull-ups, `TI_TXS0104E.pdf` p.20). | Owner, 2026-12-08 (U11 D3) |
| H-13 | MCU: **ESP32-S3-WROOM-1-N8R2** module (LCSC C2913204, 210 in stock, $3.2699 at 100, read 2026-12-08). Wi-Fi is unused; keep the antenna keep-out at the board edge. | Owner, 2026-12-08 (U11 D4) |
| H-14 | Settled by elimination (U11): the 5 V FEM rail is a **TPS61023** boost, enabled only while the radio is on (3.7 A limit, 0.1 µA shutdown, `TI_TPS61023.pdf` p.1; LCSC C919459). The TPS61099 is too weak (0.8 A switch limit). The BMV080 and camera power switches are **TPS22917** (`TI_TPS22917.pdf` p.1; LCSC C2681320). U17.6 correction: the FEM rail is on while listening as well as sending, because the LNA also runs from it (17 mA, `Heltec_HT-HC01_V2.pdf` p.13 T3.2.4.2). | U11 report 2026-12-08, owner approved D1-D4 |
| H-15 | Wake mic: **TDK T5848** (MMICT5848-00-012), I2S output, replacing the T5838 in H-4. Same 1.62-1.98 V supply, 20 µA AAD-A wake and THSEL/WAKE scheme (`hardware/datasheets/TDK_T5848_DS-000479_v1.0.pdf` p.5-6, p.14). Pins: WS, LR (tie to GND), SCK, SD (100 kΩ pull-down), WAKE, THSEL (p.10). H-12 gains a fourth SN74LV1T34 for WS (1.8 V side). Source: DigiKey 1428-MMICT5848-00-012CT-ND (13,073 in stock, $1.60 at 100, read 2026-12-08). Non-LCSC reason (M-2): LCSC C20344623 is listed but shows no stock. The datasheet is labelled preproduction (rev 1.0); DigiKey lists the part as Active. | Owner, 2026-12-08 (U15) |
| H-16 | Real-time clock: **Abracon AB1805-T3**, replacing the RV-3028-C7 in H-4 (out of stock at LCSC and DigiKey, 2026-12-08). Timekeeping 55 nA typ with an external 32.768 kHz crystal, 22 nA on the auto-calibrated RC (`hardware/datasheets/Abracon_AB18X5_UserGuide.pdf` p.23). **Powered from the 3.3 V rail, not the LIC** (U16, 2026-12-08): VCC 1.5-3.6 V operating, 3.8 V absolute maximum (`Abracon_AB18X5_UserGuide.pdf` p.18 Table 5, p.17 Table 4), and the LIC reaches 3.7 V. The rail is always on while the node is alive. Time is lost only after an AEM shutdown; rimba resyncs it. VBAT is unused. Needs a 32.768 kHz crystal; load capacitor and resistor are internal (p.3), recommended crystal **ABS07-120-32.768kHz-T, LCSC C1985240** (6,504 in stock 2026-12-08; 6 pF, ESR 55 kΩ, ±20 ppm per the LCSC listing, Abracon datasheet not yet filed) (p.4). ESR well under the 270 kΩ minimum oscillation allowance (p.21 Table 7). XI/XO PCB capacitance ≤ 1 pF (same table): crystal right beside the chip. Source: LCSC C2649355 (25 in stock + 3,000 from another LCSC supplier) or DigiKey 535-11932-1-ND (14,934 in stock, $2.11 at 100). rimba's reference firmware targets the RV-3028, so the driver must change. | Owner, 2026-12-08 (U15) |
| H-17 | 3.3 V rail: **one TPS63900**, no second footprint (owner, U16). Espressif asks for ≥ 0.5 A (`Espressif_ESP32-S3-WROOM-1_DS_v1.8.pdf` p.27 Table 6-2; `Espressif_ESP32-S3_HW_Design_Guidelines_2026-12-04.pdf` §1.3.2 p.8), sized for Wi-Fi TX at 340 mA (`Espressif_ESP32-S3_DS_v2.2.pdf` p.66 T5-7). Hutani never starts Wi-Fi or Bluetooth. Worst 3.3 V load about 230 mA (EST). TPS63900 guaranteed 0.4 A at VI ≥ 2.0 V (`TI_TPS63900.pdf` p.4); typical about 0.8 A at VI 2.65 V and about 1.05 A at 3.3 V (`TI_SLVAEW2_TPS63900_parallel.pdf` Fig. 4 p.2). **A documented deviation from Espressif's figure, accepted by the owner. Check on board 1:** 3.3 V droop during HaLow TX and a photo at VLIC = 2.65 V. TPS63900 EN follows AEM STATUS[0], so the rail cannot drain the LIC after shutdown or during a cold start. | Owner, 2026-12-08 (Q-18) |
| H-19 | Programming and debug on board 1: **spring-pin test pads** (3V3, GND, EN, GPIO0, UART0 TX/RX, USB D+/D− to the ESP32-S3's built-in USB on GPIO19/20) plus small **BOOT and RESET buttons**. No USB connector: no sleep current, no extra opening in the IP67 case. Needs a pogo jig or flying leads. | Owner, 2026-12-08 (Q-20) |
| H-20 | GPIO budget: the WROOM-1 has 36 GPIOs (`Espressif_ESP32-S3-WROOM-1_DS_v1.8.pdf` p.11-12 Table 3-1) and the leaf needs 40 after sharing I2C. **An always-on I2C GPIO expander** takes the slow lines (5 V FEM, BMV080 and camera enables, THSEL shifter power and direction, HaLow RESET_N), keeping the UART pads (H-19) and AEM STATUS[1]. The camera SCCB and the BMV080 join the main I2C bus through isolating N-FETs, so an unpowered part is never back-powered (H-8). Expander part still to choose: lowest standby current first (about 1 µA budget), then cost; every enable gets a pull-down because expander pins start as inputs. | Owner, 2026-12-08 (Q-21) |
| H-21 | Mic THSEL: a **fifth SN74LV1T34** at VCC 1.8 V (down-shift, like WS and SCK) replaces the SN74AXC1T45 in H-12. The T5848 one-wire R/W bit is constant = write (`TDK_T5848_DS-000479_v1.0.pdf` p.17), so THSEL never turns around. A 1 MΩ pull-down on the MCU side keeps the shifter input low while the MCU sleeps. The shifter is always powered from VCC1V8, so its output then holds THSEL low and no mic-side pull-down is needed (same as WS and SCK). Frees expander P3/P4 (MIC_LS_PWR, MIC_THSEL_DIR) and drops the set-DIR-first firmware rule. Worst-case leakage is about the same: LV1T34 ICC 1 µA max at 25 °C, 10 µA over −40 to 125 °C (`TI_SN74LV1T34.pdf` p.6); AXC1T45 ICCB with VCCA off 2 µA (−40 to 85 °C), 8 µA (to 125 °C) (`TI_SN74AXC1T45.pdf` p.6). Amends H-12. | Owner, 2026-12-08 (Q-22) |
| H-22 | Camera pinout source: draw the 24-pin OV2640 sheet from a **published reference schematic** for this module type (cited in the sheet notes), then **confirm on a real module with a meter** before ordering: pin-1 end and pin order, and whether AVDD 2.8 V / DVDD 1.3 V regulators are on the flex. Closes the H-9 "To verify" points once measured. | Owner, 2026-12-08 (Q-23) |
| H-23 | MCU reset: keep the 10k/1 µF RC on CHIP_PU (`Espressif_ESP32-S3_HW_Design_Guidelines_2026-12-04.pdf` p.11) and add an **unfitted footprint for an open-drain voltage supervisor** (about 3.0 V, as the guidelines advise for solar designs, p.11-12) in parallel. Fit a sub-µA part from LCSC stock only if board 1 locks up after brown-outs. | Owner, 2026-12-08 (Q-24) |
| H-18 | AEM10941 **custom mode** (CFG[2:0] = LLL) for the LIC: **VOVCH 3.70 V, VCHRDY 3.0 V, VOVDIS 2.65 V.** R1 13 MΩ, R2 3.0 MΩ, R3 2.2 MΩ, R4 30 MΩ, 1 % (RT 48.2 MΩ, 77 nA). Gives 3.708 / 3.013 / 2.648 V; 1 % worst case VOVCH ≤ 3.762 V, VOVDIS ≥ 2.616 V. Equations and limits: `ePeas_AEM10941_EVK_UG.pdf` p.6 (the DS v2.4 copy of that section carries AEM30940 headers; identical). LIC limits 3.8 V rated, 2.5 V minimum, never below (`CDA_LIC_3R8_series_2022.pdf` p.1, p.4). VLV 1.8 V; ENHV = L, R5/R6 not fitted, FB_HV floating. Usable energy 833 J nominal, 417 J at −20 °C = 3.0 days of full-photo use (E-7 just met). The AEM's own threshold accuracy is not stated; check on board 1. | Owner, 2026-12-08 (Q-19) |
| H-24 | Camera supplies on sheet 10, from the switched VCC3V3_CAM: **AVDD and DOVDD 2.8 V** from one ME6211C28M5G-N (LCSC C53099), as the Espressif ESP32-S3-EYE reference (SCH_ESP32-S3-EYE-MB V2.2 p.2, p.4) and inside the OV2640 module range (DOVDD 1.8-3.0 V, `OmniVision_OV2640_HW_AN.pdf` p.3); **DVDD 1.3 V** from an adjustable TLV75801PDBVR (LCSC C2877852) with a divider, because the datasheet allows 1.24-1.36 V (`OmniVision_OV2640_DS_v2.2.pdf` p.10 T6) and the reference's 1.5 V is outside it. No stocked fixed 1.3 V LDO at LCSC on 2026-12-08. | Owner, 2026-12-08 (Q-25) |
| H-25 | **I2C_SDA on IO39, CAM_D4 on IO16** (swapped). IO39 (MTCK) has its weak pull-up enabled after reset while EFUSE_DIS_PAD_JTAG = 0 (`Espressif_ESP32-S3_DS_v2.2.pdf` p.17 T2-1, p.18 note 7); on CAM_D4 it fed the off camera (~50-60 uA, above DOVDD + 1 V, OV2640 DS p.10 T5). On I2C_SDA it is harmless: the bus is already pulled up to 3.3 V. Cost: I2C leaves an RTC GPIO (only matters for deep-sleep I2C by the ULP). | Owner, 2026-12-09 (Q-26) |
| H-26 | **AVDD filtered from DOVDD by 2.2 ohm + 4.7 uF** (`OmniVision_OV2640_HW_AN.pdf` p.5: R/C filter when AVDD and DOVDD share a voltage). Drop at 40 mA max (DS p.10 T6) 88 mV, AVDD about 2.71 V (min 2.5 V). | Owner, 2026-12-09 (Q-27) |
| H-27 | **Clock series parts: 33 ohm on CAM_XCLK at the S3, 0R on CAM_PCLK** (AN p.14 §5.3: dedicated R/C on XCLK and PCLK so timing can be adjusted later; the ESP32-S3-EYE fits 0R R55/R56, SCH V2.2 p.4). | Owner, 2026-12-09 (Q-28) |
| H-28 | **Drawing fixes on sheets 2-9 found by the U17.4r review are made now, as their own commit**, separate from the camera install; netlist must stay identical. The clearance checker is fixed to catch them. | Owner, 2026-12-09 (Q-29) |
| H-29 | **Panel input:** the panel must have about 6 cells and an open-circuit voltage <= 5.0 V at -20 C (from its datasheet), because the AEM10941 SRC input is 5 V max, 5.5 V absolute max, and rises to the panel's open-circuit voltage when the storage is full (`ePeas_AEM10941_DS_v2.4.pdf` p.9 T3, p.10 T6). J201 gets a reverse-shunt Schottky and a low-leakage ESD diode. LBOOST stays 22 uH (50 mA ISRC, best efficiency at low light, p.10 T6, p.14 Fig. 3). | Owner, 2026-12-09 (Q-30) |
| H-30 | **VOVCH stays 3.70 V** (H-18). The LIC is rated 3.8 V from -20 to +65 C and 3.5 V up to +85 C (`CDA_LIC_3R8_series_2022.pdf` p.1); the 1 % worst case 3.762 V is inside the rating up to the product's +65 C (H-6). Board 1 logs box temperature and measures the three thresholds. | Owner, 2026-12-09 (Q-31) |
| H-31 | **AEM STATUS[1] stays wired to IO3 through R206**; its high level is BATT, about 2.65 V in shutdown (`ePeas_AEM10941_DS_v2.4.pdf` p.8 T2) against the S3 VIH 2.475 V (`Espressif_ESP32-S3_DS_v2.2.pdf` p.65 T5-4). Firmware backup: read VLIC_SENSE on every wake and save state below about 2.75 V. Board 1 checks IO3 reads high at VLIC 2.6 V. | Owner, 2026-12-09 (Q-32) |
| H-32 | **HaLow module power switch:** a TPS22917 (LCSC C2681320) on U601 VBAT + VDD_IO, enabled from a spare TCA9534 pin with a 100k pull-down, so the module draws nothing in sleep whatever its reset current is (not specified: `Heltec_HT-HC01_V2.pdf` p.14 T3.2.4.3). The module's firmware is loaded by the host on every start (Morse ESP32 driver), so power-off costs no more wake time than reset. Firmware rule: SPI and control lines low or high-Z while the module is off. Board 1 measures reset vs off. | Owner, 2026-12-09 (Q-33) |
| H-33 | **Mic up-shifts stay SN74LV1T34** (U705 SD, U706 WAKE). On paper the margin is negative: T5848 VOH >= 0.7 x VDD at 0.5 mA (`TDK_T5848_DS-000479_v1.0.pdf` p.7 T6) vs LV1T34 VIH 1.37 V at 25 C / 1.39 V (`TI_SN74LV1T34.pdf` p.6); the real load is one CMOS input. Board 1 measures the mic high level at U705/U706 and SD data integrity over temperature; board 2 changes the part if it fails. | Owner, 2026-12-09 (Q-34) |
| H-34 | **U17.6 datasheet corrections** (from the review; no owner choice involved): R209 10M -> **5.1M** so VLIC_SENSE stays <= 1.29 V at the 3.762 V VOVCH worst case, under the 1.4 V boot limit on ADC pins (`Espressif_ESP32-S3_HW_Design_Guidelines_2026-12-04.pdf` p.21); R207 LIC link 0402 -> **0805 0R** (C17477), because an 0402 jumper is rated 1 A and TX draws about 1 A (UNI-ROYAL C17168 datasheet p.5 §7; `Heltec_HT-HC01_V2.pdf` p.12); R306 FEM_EN 1M -> **100k**, because 1 uA expander leakage x 1M sits between VEN_L 0.35 V and VEN_H 1.2 V (`TI_TCA9534.pdf` p.6; `TI_TPS61023.pdf` p.5); the same leakage rule sets R504-R506 and R701-R703 to **100k** (`TI_SN74LV1T34.pdf` p.6 II +-1 uA); **R612 100k** pull-down on the HaLow SPI clock, because p.18 §4.3.4 forbids floating inputs. Heltec's SDIO reference pulls SDIO_CLK *up* (R14 10k to VDD_IO); here it is pulled down because in SPI the S3 idles SCK low (mode 0 assumed, unverified against the Morse driver), so the pull-down costs nothing while the radio is on; AEM capacitor ratings as in the e-peas BOM: C201/C203/C204 **10 uF 16 V** (C86277), C202 **22 uF 10 V** (C86295) (`ePeas_AEM10941_DS_v2.4.pdf` p.44 T11), and the 5 V FEM outputs C305/C306 22 uF 10 V; I2C pull-ups R501/R502 10k -> **3.3k** for 400 kHz with the BSS138DW isolator (C154900 p.2 Coss 25 pF; `Bosch_BME690` DS p.53 suggests 4.7k); C802 **47 pF C0G** (C1567); datasheet links fixed on Q901, Q1001 and the camera LDOs. Firmware rules collected in `docs/firmware-rules.md`. | U17.6 review, 2026-12-09 |

## 5. Regulatory

| ID | Requirement | Source |
|---|---|---|
| R-1 | First deployment: United States, HaLow in 902-928 MHz under **47 CFR §15.247** (eCFR, issue 2026-12-03, fetched 2026-12-07, https://www.ecfr.gov/current/title-47/part-15/section-15.247). The rules: (a)(2) digital modulation, 6 dB bandwidth ≥ 500 kHz; (b)(3) maximum conducted output 1 W (30 dBm); (b)(4) reduce it dB-for-dB above 6 dBi antenna gain; (d) out-of-band emissions ≥ 20 dB below in-band per 100 kHz; (e) PSD ≤ 8 dBm per 3 kHz. LinkNode's 27 dBm and H-1's reduced power are both inside (b)(3). **Open:** the reduced TX level for H-1 (from U10); whether the HT-HC01 V2 carries an FCC modular grant (otherwise the node needs its own certification). | Owner, 2026-12-07 (Q-2); rule text from eCFR |

## 6. Energy-model inputs

| ID | Requirement | Source |
|---|---|---|
| E-1 | Chainsaw wakes: budget 20 a day (false wakes included); 2 confirmed alerts a day. | Owner accepted proposal, 2026-12-08 (Q-11) |
| E-2 | Photos: up to 5 a day, daylight only, confirmed events only. A thumbnail first; full JPEG only when storage is high. | Owner accepted proposal, 2026-12-08 (Q-11); review rec. 5 |
| E-3 | BMV080: up to 8 readings a day (one per 3 h), only when ≥ 15 °C, no condensation risk and storage near full. | Owner accepted proposal, 2026-12-08 (Q-11) |
| E-4 | BME690: p/h/T every 15 min, stored; one gas scan an hour. 6 batch uploads a day; alerts sent at once. | Owner accepted proposal, 2026-12-08 (Q-11) |
| E-5 | Radio budgeted at 21-27 dBm until TX current is measured at lower levels on board 1; final level stays open (R-1). | Owner accepted proposal, 2026-12-08 (Q-11) |
| E-6 | Panel about 10 × 10 cm poly-Si. Design light: typical day 100 Wh/m², worst day 15 Wh/m² (estimates). | Owner accepted proposal, 2026-12-08 (Q-11); review lines 56-66 |
| E-7 | Autonomy: 3 days without sun, checked at 25 °C and −20 °C. Result: 250 F gives 7.5 d nominal and 3.8 d cold at full activity (`docs/power-budget.md`). | Owner accepted proposal, 2026-12-08 (Q-11); review line 67 |

## Questions and answers

| ID | Question (todo) | Answer | Date |
|---|---|---|---|
| Q-1 | U1: keep LinkNode's defaults (PCBWay default stack-up, LCSC, cheapest process, no via-in-pad, title blocks, name), and the goal order? | Keep all the defaults and the name `hutani`. Goal: **lowest power first, cheapest per node second**. → G-1, M-1…M-5 | 2026-12-07 |
| Q-2 | U2: which country is the first forest in? | United States, 902-928 MHz. → R-1 | 2026-12-07 |
| Q-3a | U3: which HaLow radio for the leaf node? | HT-HC01 V2 at low TX power. → H-1 | 2026-12-07 |
| Q-3b | U3: which host bus? | SPI. → H-2 | 2026-12-07 |
| Q-4 | U4: which node first, which network? | Leaf first; rimba store-carry-forward. → N-1, N-2 | 2026-12-07 |
| Q-5 | U5: which storage? | Lithium-ion capacitor. → H-3 | 2026-12-07 |
| Q-6 | U6: which optional parts on board 1? | Everything: RTC, camera connector and BMV080. Follow-up: the BMV080 and the camera each get a power switch and capture as needed. → H-4, H-5, H-8 | 2026-12-07 |
| Q-7 | U7: enclosure and environment? | Target IP67 with a BMV080 vent; initial work in a 3D-printed resin case. → H-6, H-7 | 2026-12-07 |
| Q-8 | U8: cost target and quantities? | Quantities now: 10 (board 1), 100 (pilot). Price target after U11. → G-2 | 2026-12-07 |
| Q-9 | U13: which DVP camera? | OV2640. → H-9 | 2026-12-07 |
| Q-10 | U14: which lithium-ion capacitor? | CDA LIC1335Q3R8257 (250 F) from DigiKey. → H-3 | 2026-12-07 |
| Q-11 | U10: energy-model inputs (events, photos, BMV080, uploads, TX power, panel, light, autonomy)? | Accepted the proposed numbers ("ok looks good"). → E-1…E-7 | 2026-12-08 |
| Q-12 | U11 D1: which 3.3 V converter? | TPS63900. → H-10 | 2026-12-08 |
| Q-13 | U11 D2: where does the mic's 1.8 V come from? | AEM10941 LVOUT. → H-11 | 2026-12-08 |
| Q-14 | U11 D3: which mic level shifting? | Option B: 3× SN74LV1T34 + SN74AXC1T45. → H-12 | 2026-12-08 |
| Q-15 | U11 D4: module or bare chip? | ESP32-S3-WROOM-1-N8R2 module. → H-13 | 2026-12-08 |
| Q-16 | U15: which wake mic, since the T5838 is unavailable? | T5848 (I2S). → H-15 | 2026-12-08 |
| Q-17 | U15: which RTC, since the RV-3028-C7 is out of stock? | AB1805-T3. → H-16 | 2026-12-08 |
| Q-18 | U16: TPS63900 is rated 0.4 A; Espressif asks for 0.5 A. One, one + spare footprint, or two? | One TPS63900 only. → H-17 | 2026-12-08 |
| Q-20 | U17: how is board 1 programmed and debugged? | Spring-pin pads + BOOT/RESET buttons, no USB connector. → H-19 | 2026-12-08 |
| Q-21 | U17: 36 GPIOs, 40 needed. Cut 4 lines, add an I2C expander, or use the bare chip? | I2C GPIO expander. → H-20 | 2026-12-08 |
| Q-22 | U17: THSEL is write-only on the T5848. Keep the SN74AXC1T45 or use a fifth SN74LV1T34? | Fifth LV1T34. → H-21 (amends H-12) | 2026-12-08 |
| Q-23 | U17: where do the 24-pin OV2640 pinout and supply arrangement come from? | Published reference schematic, then a meter check on a real module. → H-22 | 2026-12-08 |
| Q-24 | U17: add a spare supervisor footprint on CHIP_PU? | Yes, unfitted. → H-23 | 2026-12-08 |
| Q-19 | U16: AEM10941 thresholds for the LIC? | 3.70 / 3.0 / 2.65 V. → H-18 | 2026-12-08 |
| Q-25 | U17.4: OV2640 DVDD: 1.5 V as Espressif, 1.3 V with an adjustable LDO, or 1.2 V fixed? | 1.3 V, TLV75801 adjustable. → H-24 | 2026-12-08 |
| Q-26 | U17.4r: IO39 pull-up back-powers the off camera: swap CAM_D4/I2C_SDA, eFuse + firmware, or firmware only? | Swap pins. → H-25 | 2026-12-09 |
| Q-27 | U17.4r: AVDD/DOVDD on one net: 2.2 ohm R/C, 0R link, ferrite, or leave? | 2.2 ohm R/C. → H-26 | 2026-12-09 |
| Q-28 | U17.4r: XCLK/PCLK series parts: 33 ohm + 0R, 0R both, or none? | 33 ohm XCLK, 0R PCLK. → H-27 | 2026-12-09 |
| Q-29 | U17.4r: drawing clashes on approved sheets 2-9: fix now as own commit, with the camera install, or later? | Fix now, own commit. → H-28 | 2026-12-09 |
| Q-30 | U17.6: panel input limits and protection at J201? | Spec + protect, keep 22 uH. → H-29 | 2026-12-09 |
| Q-31 | U17.6: lower VOVCH for LIC temperature margin? | Keep 3.70 V. → H-30 | 2026-12-09 |
| Q-32 | U17.6: STATUS[1] high-level margin into IO3? | Keep, firmware backup on VLIC_SENSE. → H-31 | 2026-12-09 |
| Q-33 | U17.6: HaLow module power in sleep: load switch, 0R link, or as is? | Load switch. → H-32 | 2026-12-09 |
| Q-34 | U17.6: mic up-shift VOH margin: keep LV1T34 or dual-supply translator? | Keep, measure on board 1. → H-33 | 2026-12-09 |

## Still open from these answers

- R-1: FCC §15.247 cited (2026-12-07). Still to do: pick the reduced TX level for H-1, and check the HT-HC01 V2 FCC modular grant.
- H-2: SPI confirmed in mm-iot-esp32 2.10.4 (an alpha port, no licence); check that the HT-HC01 V2 BCF works with it.
- H-3: part chosen (LIC1335Q3R8257); size confirmed by U10; AEM thresholds set in H-18 (2026-12-08).
- G-2: set the price target after U11.
- Sourcing (U15): mic → T5848 (H-15), RTC → AB1805-T3 (H-16). Still open: AEM10941 stock and price (Mouser or an e-peas rep; owner to check by hand). Not at LCSC: T5848 (no stock), BMV080, AEM10941, LIC; each needs its M-2 reason in the BOM.
