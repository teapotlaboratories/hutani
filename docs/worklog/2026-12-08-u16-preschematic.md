# 2026-12-08: U16 pre-schematic checks

The owner said "let's continue" after the first push. Before the schematic, U16 checks three values against their
datasheets.

## (a) AB1805 real-time clock
- **Supply range:** VCC 1.5-3.6 V operating, 3.8 V absolute maximum (`Abracon_AB18X5_UserGuide.pdf` p.18 Table 5,
  p.17 Table 4). **It cannot sit on the LIC (up to 3.7-3.8 V) as H-16 assumed.**
  - The 3.3 V rail is always on while the node is alive, so the AB1805 goes on 3.3 V.
  - It loses time only when the AEM shuts down at the bottom threshold; rimba resyncs time from the network.
  - VBAT is unused (max 3.6 V, same reason).
- **Crystal:** the load capacitor and resistor are integrated (p.3). Abracon recommends the ABS07-120-32.768kHz-T
  (p.4); its load capacitance is still to be read from the ABS07 datasheet.
  - Keep the PCB capacitance on XI/XO ≤ 1 pF (p.21 Table 7, CEX), so place the crystal right next to the chip.
- **Other parts:**
  - AF pin: 47 pF to VSS, only if autocalibration is used (p.47).
  - I2C: 6 µA typ only during a burst (p.23). The pull-ups draw nothing while the bus idles high.

## (b) AEM10941 thresholds for the LIC
- **A labelling defect:** in `ePeas_AEM10941_DS_v2.4.pdf`, pages 21-30 carry AEM30940 headers and footers
  (DS-AEM30940-v1.7).
  - Its CFG table and custom-mode equations were cross-checked against `ePeas_AEM10941_EVK_UG.pdf` p.5-6
    (UG-AEM10941_QFN28_EVK2.6 v1.0) and are identical.
- **The LIC's limits:** rated 3.8 V, minimum 2.5 V, "do not discharge below minimum working voltage"
  (`CDA_LIC_3R8_series_2022.pdf` p.1, p.4). Operating −20 to +65 °C at 3.8 V.
- **Custom mode:** CFG[2:0] = LLL; R1-R4 set the thresholds (EVK UG p.6).
  - Limits: 1 MΩ ≤ RT ≤ 100 MΩ; VCHRDY + 0.05 ≤ VOVCH ≤ 4.5; VOVDIS + 0.05 ≤ VCHRDY ≤ VOVCH − 0.05;
    VOVDIS ≥ 2.2 V.
  - VLV is 1.8 V in custom mode. HVOUT is unused (ENHV = L), so R5/R6 are not fitted and FB_HV stays floating.
- **Proposed targets:**
  - VOVCH 3.70 V: margin under 3.8 V for 1 % resistors.
  - VCHRDY 3.0 V.
  - VOVDIS 2.65 V: margin over 2.5 V. After shutdown the LIC keeps leaking about 5 µA, which is about 52 mV a month
    at 250 F.
- **E24 set** (`scratch/u16`): R1 13 MΩ, R2 3.0 MΩ, R3 2.2 MΩ, R4 30 MΩ, RT 48.2 MΩ.
  - Result: VOVCH 3.708, VCHRDY 3.013, VOVDIS 2.648 V.
  - 1 % worst case: VOVCH ≤ 3.762 V, VOVDIS ≥ 2.616 V. The divider draws 77 nA.
  - The AEM's own comparator accuracy is not in the datasheet (not found); verify on board 1.
- **Cost in autonomy:** the window shrinks from 3.8-2.5 to 3.70-2.65 V. Usable energy goes from 1024 J to 833 J, and
  the cold case (125 F) gives 417 J = 3.0 days of full-photo use. That just meets E-7. With thumbnails only it is
  5.1 days.
- **The TPS63900 sits on the LIC directly,** so its EN must follow AEM STATUS[0]. Otherwise the 3.3 V rail keeps
  draining the LIC after the AEM's shutdown, and during a cold start. Same for the TPS61023 enable.

## (c) 3.3 V converter vs Espressif's 500 mA
- **Espressif asks for ≥ 0.5 A:**
  - WROOM-1 DS v1.8 p.27 Table 6-2;
  - hardware design guidelines §1.3.2 p.8.
  - The basis is Wi-Fi TX: 340 mA peak at 802.11b 21 dBm (`Espressif_ESP32-S3_DS_v2.2.pdf` p.66 Table 5-7).
- **TPS63900 guaranteed rating:** 0.4 A for VI ≥ 2.0 V, VO 3.6 V (DS p.4). Peak switch current limit 1.33 A min
  (p.5).
- **TI SLVAEW2 Fig. 4 (typical):** about 0.8 A at VI 2.65 V, about 1.05 A at 3.3-3.8 V.
  - Cross-check from the guaranteed 1.33 A limit: Iout ≈ (1.33 − ripple/2) × η × VI/VO ≈ 0.8 A at 2.65 V
    (estimate).
- **Hutani never starts Wi-Fi or Bluetooth.** Worst 3.3 V load if everything ran at once:
  - S3 at 240 MHz 66 mA (DS p.67)
  - HaLow VBAT TX 45 mA
  - camera about 45 mA
  - BMV080 68 mA
  - BME690 3 mA
  - Total about 230 mA (estimate). Firmware sequencing keeps the BMV080 and the camera apart.
- **Options for the owner:** one TPS63900; one plus a spare not-fitted footprint for a second in parallel; or two
  fitted (+75 nA).

## Owner decisions
- **Q-18 → H-17:** one TPS63900 only, accepted as a documented deviation from Espressif's 0.5 A.
  - Check on board 1: droop at VLIC 2.65 V during HaLow TX and a photo.
- **Q-19 → H-18:** 3.70 / 3.0 / 2.65 V with 13 / 3.0 / 2.2 / 30 MΩ.
  - Energy model updated: 833 J usable, 3.0 days at −20 °C.
- **Crystal:** ABS07-120-32.768kHz-T, LCSC C1985240, 6,504 in stock.
  - 6 pF, ESR 55 kΩ per the LCSC listing; the Abracon datasheet is not filed yet.
- U16 done. Every pre-schematic value is now set. The schematic waits for the owner's go.
- State saved before a context reset (owner asked). Next is the schematic, as U17, after the owner's go.
