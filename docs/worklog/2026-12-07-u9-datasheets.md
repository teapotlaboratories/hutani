# 2026-12-07: U9 datasheets, U2 FCC citation, U3 SPI check

Owner said go (2026-12-07). Order: the AEM10941 first, then lithium-ion capacitor candidates, then the ESP32-S3,
T5838, BME690, BMV080 and RV-3028-C7. The FCC and SPI checks run alongside.

## AEM10941 (2026-12-07)

- Fetched from e-peas.com/documents/AEM10941/: DS v2.4 (Nov 2026, 52 pages), the EVK user guide and the app note.
  Filed in `hardware/datasheets/` with index lines.
- **Document defect:** DS v2.4 pages 21-30 carry the header "DS-AEM30940-v1.7", text copied from the RF harvester's
  datasheet. Table 9 (p.27) was cross-checked against the EVK UG Table 2 p.5. The two are identical, so the CFG
  thresholds are trusted. The p.22 LDO and p.23-24 mode text mentions the AEM30940, so treat it as family behaviour
  and re-check it on the bench.
- Figures (DS v2.4 Table 6, p.10-11, 25 °C):
  - Cold start: 380 mV at 3 µW.
  - Source: 0.05-5 V; ISRC up to 110 mA with 10 µH, or 50 mA with 22 µH.
  - BATT: up to 4.5 V. IQ on BATT is 400 nA with the LDOs off and 600 nA with them on (VBATT = 3 V).
  - LVOUT: 1.2 or 1.8 V, 20 mA maximum.
  - HVOUT: 1.8 V up to VOVDIS - 0.3 V, 80 mA maximum.
  - TCRIT: 400-800 ms warning before shutdown. TJ: -40 to +85 °C (p.9).
- Table 9 p.27, CFG[2:0], as VOVCH / VCHRDY / VOVDIS / VHV / VLV:
  - HHH: 4.12 / 3.67 / 3.60 / 3.3 / 1.8 (Li-ion).
  - HHL: 4.12 / 4.04 / 3.60 / 3.3 / 1.8.
  - HLH: 4.12 / 3.67 / 3.01 / 2.5 / 1.8.
  - HLL: 2.70 / 2.30 / 2.20 / 1.8 / 1.2.
  - LHH: 4.50 / 3.67 / 2.80 / 2.5 / 1.8.
  - LHL: 4.50 / 3.92 / 3.60 / 3.3 / 1.8.
  - LLH: 3.63 / 3.10 / 2.80 / 2.5 / 1.8.
  - LLL: custom mode (R1-R4 for the thresholds, R5/R6 for VHV; RT 1-100 MΩ; VOVDIS ≥ 2.2 V; VOVCH ≤ 4.5 V; p.28).
- **BWLR1E decoded:** CFG = HHH is the Li-ion mode (4.12 / 3.67 / 3.60 V, LDOs 3.3 / 1.8 V). That matches its
  LiPo. U12 had this as unverified; it is now resolved.
- **BWLR1E deviation:** DS rev 1.6 (May 2023, p.52) changed the unused SET_OVCH, SET_CHRDY and SET_OVDIS pins from
  "left floating" to "connected to BUCK" (also on p.27). BWLR1E Rev 5 (schematic dated 2023-09-26) leaves all three
  unconnected (U12 netlist). Hutani must tie them to BUCK, or use custom mode.
- **What this means for the review's power path and H-3 (LIC):**
  - The review wanted HVOUT to supply 3.3 V for the ESP32-S3 and sensors. That needs VOVDIS ≥ 3.6 V (VHV ≤
    VOVDIS - 0.3 V), which uses only the top of an LIC's window and wastes most of its energy. HVOUT is also limited
    to 80 mA, which needs checking against ESP32-S3 active current and the BMV080 (review: under 68 mA average).
  - LVOUT at 1.8 V (20 mA) suits the T5838 rail.
  - Leaning towards BWLR1E's pattern: STATUS[0] enables an external regulator from BATT, so the LIC can discharge
    down to its own minimum. Use custom mode for the LIC window. This is for U11; it needs the LIC datasheet.
  - LTO/LIC check: VOVDIS cannot go below 2.2 V (p.28).

## Owner's camera candidate: LCSC C52160596 (2026-12-07)

- The page (read 2026-12-07) is titled "LCKFB-GC2093-200W-MIPI-AF-V1", JLCLAB. The listed attributes are 1/2.9",
  2.8 µm pixels, 60 fps and -30 to +85 °C. **The page is inconsistent:** its description text is for a DW9714P
  autofocus (VCM) driver chip, not a camera. The linked "datasheet" is a 68-character stub. The page gives no
  pinout, rails, currents, price or stock.
- **It does not fit:** by its own name it is a MIPI module, and the ESP32-S3 camera input is DVP only (8-16 bit, up to
  40 MHz). See `hardware/datasheets/Espressif_ESP32-S3_DS_v2.2.pdf` §4.2.1.4 p.52; "MIPI" does not appear anywhere
  in that datasheet. Autofocus also adds a VCM drive current (power-first, G-1).
- Next: propose DVP camera candidates on LCSC in U11, if the owner agrees.

## U13: camera candidates from AliExpress, searched with headless Chrome (2026-12-07)

- Searched with headless Chrome (`--dump-dom`; scripts in `scratch/u13/tools/`). AliExpress served a Japanese locale
  from geo-IP, so prices are in JPY. Searches covered ov2640/ov3660/ov5640/gc2145 DVP. The OV5640 listings are
  mostly autofocus, often MIPI, so they were dropped. Listings read 2026-12-07:
  - OV2640, 66°, 21 mm, "DVP 24PIN … YUV RGB JPEG": aliexpress.us/item/1005012253252558.html, 857 JPY.
  - OV3660, 68°, 21 mm, "DVP … YUV": aliexpress.us/item/1005013445301250.html, 792 JPY.
  - GC2145, "fixed focus, DVP, 1616×1232, YUV RGB": aliexpress.us/item/1005013485460241.html, 706 JPY. No datasheet
    found, and the listing names no JPEG output.
- OV2640 (DS v2.2 p.1, p.10; HW AN p.3, p.6, p.11):
  - Rails: AVDD 2.8 V, DVDD 1.3 V and DOVDD 1.71-3.3 V. A 3.3 V I/O works with the ESP32-S3 directly.
  - Active current at UXGA 15 fps: analog 30 mA, digital 45 mA in JPEG mode, I/O 6 mA (typical).
  - PWDN standby: 900 µA typical, 2000 µA maximum. OmniVision says power-down is not supported for power saving.
    → H-8 (a power switch) is required, not optional.
  - Power-off order: XCLK low; AVDD, then DVDD, then DOVDD off; PWDN and RESET low. This also avoids back-powering.
  - Stable image 0-50 °C.
- OV3660 (product brief only): 2 rails (embedded 1.5 V core regulator), active 98 mA, standby 20 µA. **I/O is 1.8 or
  2.8 V only**, so it would need level shifting on about 12 DVP lines from the 3.3 V ESP32-S3.
- Not yet verified: the 24-pin FPC pinout of these modules (no drawing on file); whether the module carries its own
  LDOs (the AN p.3 reference module takes the AVDD, DVDD and DOVDD rails from the host); and IR-cut on the lens.
  The "850 nm night vision" variants are left out for daylight colour; the owner chose daylight-only photos.
- Owner chose OV2640 (2026-12-07) → H-9, Q-9 in requirements.

## H-3 lithium-ion capacitor (2026-12-07)

- Found the CDA LIC (3.8 V) series datasheet on LCSC's datasheet host (`hardware/datasheets/CDA_LIC_3R8_series.pdf`).
  - p.1: rated 3.8 V, minimum 2.5 V, -20 to +65 °C at 3.8 V and -20 to +85 °C at 3.5 V.
  - p.2: 72-hour leakage 1-5 µA for 10-250 F. That is µA-budget friendly, against the review's supercap concern.
  - p.4: UN3508, not DOT/IATA-regulated, so easy shipping.
- An LCSC search for the part numbers, "LIC1620", "CDA LIC" and voltage/capacitance strings found nothing
  (2026-12-07, headless Chrome). Stock and sourcing move to U11. Other brands seen in a web search: Taiyo Yuden LIC
  (3.8/2.2 V; the Mouser PDF was blocked to automation), Vina VLC, Tecate TPLC, CAP-XX LY13R8 (404).
- **Sizing (my arithmetic, an estimate):** E = ½C(Vmax² - Vmin²).
  - The 3.8 → 2.5 V window gives 4.10 J/F. The review's 650 J needs about 160 F.
  - 250 F gives about 1020 J (about 4.7 days at 60 mWh/day). 120 F gives about 490 J.
  - The AEM10941 has no built-in CFG mode for 3.8/2.5 V. Options: LLH (3.63/3.10/2.80 V), which gives about 2.67
    J/F; or custom mode (DS p.28) for about 3.75/3.0/2.6 V, to set in U10/U11.
  - Use an external regulator from BATT (BWLR1E pattern), because HVOUT ≤ VOVDIS - 0.3 V caps it at about 2.3 V.

## U2: FCC (2026-12-07)

- eCFR versioner API, title 47 part 15 §15.247, issue date 2026-12-03 (the newest; asking for 2026-12-07 returns 404).
  Raw XML is in `scratch/u2/s15247.xml`.
  - (a)(2): digital modulation allowed in 902-928 MHz; 6 dB bandwidth ≥ 500 kHz.
  - (b)(3): 1 W conducted. (b)(4): above 6 dBi gain, reduce dB-for-dB.
  - (d): -20 dBc out of band per 100 kHz.
  - (e): PSD ≤ 8 dBm/3 kHz.
- My arithmetic: a 1 MHz channel is about 333 × 3 kHz, so the PSD cap alone would allow about 33 dBm. The 1 W
  conducted limit is what binds. To check: HaLow 1 MHz 6 dB bandwidth ≥ 500 kHz (measure), and an HT-HC01 V2 FCC ID.

## U3: SPI host support (2026-12-07)

- github.com/MorseMicro/mm-iot-esp32: tag 2.10.4 = 96d9bf43616347e39789081e877ba5224f6bff8d, last pushed
  2026-03-13, no licence.
- The README calls it an "alpha port" (lines 6-14). Its porting tool logs "Put MM chip into SPI mode [PASS]".
- `framework/mm_shims/mmhal_wlan.c:79-93` uses `spi_bus_initialize(SPI2_HOST…)` and `spi_bus_add_device`. There is
  no SDIO host in the ESP32 shim, so H-2 (SPI) is the only option there.
- The examples carry `sdkconfig.defaults.esp32s3`.
- A forum post says 2.10.4 no longer bundles board BCFs. Heltec's `bcf_mf08551.bin` must come from Heltec; check
  that it loads.

## U14: LIC sourcing beyond LCSC (2026-12-07)

- DigiKey answers headless Chrome with a Cloudflare challenge. Not bypassed. Mouser and Newark timed out through
  the page fetcher. DigiKey pages were read through the page fetcher. **Its product fields are a model-extracted
  summary, not verbatim, so re-read them before any order.**
- **DigiKey carries the whole CDA LIC series:** 23 parts, all "Active", all -20 to 65 °C. Read 2026-12-07 from
  digikey.com/en/products/result?keywords=zhifengwei%20LIC and the product pages:
  - LIC1335Q3R8257: 250 F, 13 × 36.5 mm. 601 in stock. $8.95 at 1, $6.726 at 10, $5.84 at 50. 6-week lead time.
  - LIC1620Q3R8257: 250 F, 16 × 21.5 mm. 366 in stock. $10.38 at 1, $7.888 at 10, $6.583 at 100.
  - LIC1320Q3R8127: 120 F, 13 × 21.5 mm. 504 in stock. $6.45 at 1, $4.736 at 10, $3.842 at 100.
  - LIC1030Q3R8127: 120 F, 10 × 31.5 mm. 1,129 in stock. Same price as LIC1320Q3R8127.
  - LIC1030Q3R8107: 100 F, 10 × 31.5 mm. 1,264 in stock. $3.609 at 100.
  - LIC1325Q3R8157: 150 F, 13 × 26.5 mm. 391 in stock. $5.52 at 1. Not in the 2022 datasheet table.
  - LIC1635Q3R8457: 450 F, 16 × 36.5 mm. 363 in stock. $7.53 at 1. Also not in the table.
  - The pages don't say whether the stock is DigiKey's own or a marketplace seller's.
- **Tecate TPLC** (tecategroup.com/products/lithium-ion-capacitors, read 2026-12-07):
  - 72 h leakage at 25 °C: 7 µA for 100-150 F at 12.5 × 25 mm; 12 µA for 200-220 F at 16 × 25 mm; 35 µA for 270 F.
  - Rated -15 to +70 °C.
  - DigiKey TPLC-3R8/200MR16X25: 0 in stock (25 due 2027-02-01), $7.886 at 100.
- **Vina VLC RS:** 2.2 V minimum, -30 to +70 °C (+85 °C at 3.5 V). Availability not checked.
- **LICAP LC0200:** -10 °C minimum, which fails the target.
- **Taiyo Yuden LIC:** listed as Obsolete at DigiKey and Mouser (search snippets).
- Leakage at 72 h, 25 °C, from the datasheets:
  - CDA: 3 µA for 120 F, 5 µA for 250 F. The lowest found.
  - Tecate: 7-12 µA.
  - All are well under the review's supercap concern. They still go into U10.
- Owner chose CDA LIC1335Q3R8257 (250 F, 13 × 36.5 mm) from DigiKey on 2026-12-07 → H-3, Q-10.
