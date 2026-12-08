# Forest Node Feasibility

Design review, 7 December 2026. Each research claim was checked by three independent reviewers (research run `wf_610abed8-14a`). Energy figures are order-of-magnitude estimates, not measurements.

## Verdict

**The forest node works as a sleeping sensor, but not as a mesh where every node relays.**

A node built from an ESP32-S3, a TDK T5838 wake mic, a Bosch BME690 and a sleeping HaLow radio idles at about 90 µA. A palm-sized solar panel and a supercap can carry that under the canopy.

Relaying breaks the budget: a listening HaLow radio needs about 2.4–3.3 Wh a day. Split the network into sleeping leaf nodes and a few well-powered relays, as Dryad's Silvanet already does.

| Key figure | Value |
|---|---|
| Leaf node asleep, listening for chainsaws | ≈90 µA |
| Leaf node energy per day, before the camera | 30–60 mWh |
| Always-listening HaLow relay energy per day | 2.4–3.3 Wh |
| HaLow node spacing to plan under canopy | 100–300 m |

## Network: put the relaying on a few big-panel nodes in canopy gaps

```
          canopy gap
        [Relay node]  ── always-on link ──▶  [Border gateway] ──▶ LTE-M / satellite ──▶ cloud
        large panel,                          PoE or solar
        bigger storage
       ▲   ▲      ▲   ▲
       ┆   ┆      ┆   ┆   short, infrequent HaLow bursts
  [Leaf] [Leaf] [Leaf] [Leaf]   ← on tree trunks, 100–300 m apart
  asleep ≈90 µA; wake on sound or timer
```

- **Leaf nodes** sleep, then wake on a chainsaw-like sound or a timer. They send short HaLow bursts and go back to sleep.
- **Relay nodes** keep their radio listening, so they get large panels and storage. Place them in canopy gaps or on poles.
- **Border gateway** connects to the internet over LTE-M or satellite.
- Dryad's Silvanet uses the same split: 8×8 cm panels on its sensors, 50×25 cm panels on its mesh gateways.

## Energy

### A relay needs about 50× a leaf node's daily energy

| Item | Daily energy | Notes |
|---|---|---|
| Leaf node asleep (MCU, mic, BME690, radio asleep) | ≈7 mWh | ≈90 µA |
| BMV080, one reading an hour | ≈14 mWh | 0.6 mW average in duty-cycle mode |
| Leaf node total | 30–60 mWh | Includes 10–20 events and uploads |
| Relay listening all day (MM6108) | 2.4–3.3 Wh | 26–37 mA receive |

- The camera is not included: its current and night performance were not verified.
- Each second of HaLow transmit costs about 0.7 J.

### The forest floor gets 10–100× less light than a canopy gap

| Location | Irradiance |
|---|---|
| Fully shaded understory, sunny | 3.7–17.7 W/m² |
| Fully shaded understory, overcast | 1.8–14.4 W/m² |
| Canopy gap (occasional) | 87–349 W/m² |

- **Diffuse light:** under dense canopy, 50–100% of the light reaching the floor is diffuse. Size panels for diffuse light.
- **Panel type:** below about 35 W/m², poly-Si slightly beat mono-Si. Amorphous Si gave about one tenth the power.
- **Limits of the data:** it comes from one summer site in Beijing and one conifer site in California. Tropical forest and winter will be darker.

### Leaf node sizing (rough estimate)

- **Panel:** about 10×10 cm of crystalline silicon (2–4× margin), for summer conditions.
- **Storage:** 3 days of autonomy at about 60 mWh a day is about 650 J. Discharging from 5 V to 2.8 V, that needs about 75 F, for example two 150 F cells in series.
- **Heat:** supercap leakage rose about 40× from 25 °C to 85 °C in one test. Consider an LTO cell or a lithium-ion capacitor instead.

## Node power path: give the radio its own converter

```
Solar panel ──▶ AEM10941 (MPPT) ──┬──▶ 1.8 V LDO out ──(level shift)──▶ T5838 mic (20 µA, WAKE pin)
 ≈10×10 cm c-Si                   ├──▶ 3.3 V LDO out ──▶ ESP32-S3 + BME690 (≈20 + 50 µA)
                                  │                          └─(load switch)─▶ BMV080 (optional, hourly)
                                  ▼
                               Storage ──▶ Buck-boost (bulk caps) ──▶ HaLow MM6108 (≈209 mA TX peak)
                         ≈75 F supercap or LTO                            └──▶ Camera (optional)
```

- **Harvester outputs:** the AEM10941 output ratings were not verified, because its datasheet could not be downloaded. Check them before relying on its regulated outputs.
- **Radio supply:** HaLow transmit peaks of about 209 mA come straight from storage through a separate converter.
- **BMV080 supply:** it needs a fixed 3.3 V ±5% laser rail.
- **T5838 supply:** it runs only at 1.62–1.98 V, so its WAKE, THSEL, CLK and DATA lines need level shifting to the ESP32-S3.

## Power control

### BMV080: cut its power instead of using its sleep mode

- **Why not sleep mode:** it still draws under 30 µA, about a third of the node's sleep budget.
- **Why not duty-cycle mode:** the ESP32-S3 has to call `bmv080_serve_interrupt()` repeatedly, and the interrupt-pin method doesn't work in that mode.
- **Plan:** put the sensor behind a load switch and take one reading an hour, while the MCU is awake anyway.

One hourly reading:

| Step | Duration | Notes |
|---|---|---|
| Switch on | – | Load switch closes |
| Start-up | 1.9 s (polling) / 2.9 s (interrupt pin) | Laser warming up |
| Integration | ≈10 s (DFRobot example) | Under 68 mA average |
| Read, switch off | – | Result goes to the MCU, power is cut |

- **Energy:** roughly 18 mWh a day at one reading an hour, plus the ESP32-S3's awake time. This is an estimate.
- **When to skip:** skip the reading when storage is low or the night is cold or damp. The sensor is rated +15 to +65 °C, and condensation is not allowed.
- **To confirm:** check Bosch's SDK for the shortest integration time the fast-response algorithm accepts, and for its power-down sequence.

### T5838: keep it on, but control it

The mic is the node's ear, so it can't be switched off while listening. It needs control over how often it wakes the MCU, and clean wiring for sleep.

1. **Hold the PDM clock low in sleep** (ESP32-S3 GPIO hold). A floating clock can pull the mic out of its 20 µA mode.
2. **Use low-leakage level shifting:** one-direction translators with nA quiescent current, and no pull-ups on WAKE or THSEL.
3. **Make the threshold self-tuning:** count wakes per hour. If most are false, raise the threshold one 2.5 dB step; lower it when it's quiet. Set the low-pass filter (1.1–4.4 kHz range) to cut birds and insects.
4. **Take a cheap first look:** after a wake, record about 200 ms and check for energy in the chainsaw band before booting the full model or the radio. If nothing's there, go back to sleep early.
5. **Try the 110 µA digital mode** if wind triggers too often. Its fixed 165–905 Hz band covers the chainsaw fundamental.
6. **Fall back when energy is low:** when storage is nearly empty, put the mic to sleep (0.8 µA) and rely on timed wakes until it recharges.

## Part scorecard: four fit, one breaks the budget, three need changes

| Part | Verdict | Key figures | Why |
|---|---|---|---|
| ESP32-S3 + Edge Impulse | Fits | 7 µA deep sleep (chip); 20–25 µA on real boards | The WAKE pin on an RTC GPIO wakes it without the ULP coprocessor. |
| TDK T5838 wake mic | Fits | 20 µA listening; 1.62–1.98 V supply | Needs a 1.8 V rail and level shifting. |
| Bosch BME690 | Fits | ≈50 µA at one reading per 5 min; 0.11 µA asleep | Cheap to run. The BSEC library runs when the MCU wakes. |
| HaLow MM6108, sending only | Fits | 1 µA deep sleep; ≈209 mA TX at 21 dBm | Fine if bursts are short and rare. |
| HaLow mesh, every node relays | Breaks the budget | 26–37 mA listening; 2.4–3.3 Wh/day | The shaded floor gets under 20 W/m²; a small panel can't supply it. |
| rimba protocol | Change | Draft 0.28; no license; link layer undecided | Matches your hardware. Treat it as a research base. |
| Bosch BMV080 | Change | 182 mW continuous; 0.6 mW hourly; +15 to +65 °C | Sleep still draws under 30 µA, so cut its power instead. Condensation is not allowed. |
| Supercap-only storage | Change | ≈75 F for 3 days at 60 mWh/day | Leakage rises ≈40× from 25 to 85 °C. Consider LTO or a lithium-ion capacitor. |

### Other component figures

- **MM6108 power modes:**
  - Hibernate (wakes on an external interrupt): 0.05 µA.
  - Snooze: 42 µA.
  - Listening: 26–37 mA, plus 4.5 mA on the front-end supply.
  - Active receive: 27–54 mA.
  - Power-save modes: DTIM10 ≈95–155 µA; DTIM3 ≈190–395 µA.
- **MM8108:** Morse Micro claims 37% system transmit efficiency, against about 8.45% for the ESP32-S3's Wi-Fi. It still peaks at about 1.08 W at 26 dBm.
- **HaLow range:**
  - In one obstacle-rich test with no line of sight, commodity dongles lost the link beyond about 120 m.
  - In a forest test with TaiXin TXW8301 bridges at 14 dBm under EU rules, the link reached about 300 m (1.23 km in an open field).
- **Off-the-shelf HaLow bridges:** the tested unit drew about 100 mA at 5 V in standby, about 12 Wh a day. Use a module-level radio driven by the ESP32-S3 instead.
- **rimba:**
  - Protocol: a delay-tolerant, store-carry-forward protocol carrying BPv7 bundles with CBOR payloads over 802.11ah.
  - Reference hardware: ESP32-S3 with an MM6108 radio (morsemicro/halow SDK 2.10.4) and an RV-3028-C7 real-time clock.
  - Repository status: created June 2026, last pushed August 2026.

## Comparison with Dryad Silvanet WF-4P Pro

Dryad detects fire by smell and sends its data over LoRa. This design detects chainsaws by sound and can send evidence over HaLow.

| Aspect | Dryad WF-4P Pro | Your node |
|---|---|---|
| Purpose | Wildfire detection, microclimate | Chainsaw detection, trespasser photos, environment |
| Detection | On-board AI combining VOC, CO and particle data | Wake-on-sound mic plus Edge Impulse model; camera |
| Sensors | Temperature, humidity, pressure, VOC, CO 0–10 ppm, PM2.5/PM10 | BME690, BMV080, T5838 mic, OmniVision camera |
| Power | 8×8 cm panel, supercaps, no battery | AEM10941, supercap or LTO, ≈10×10 cm panel |
| Environment | −20 to +65 °C, 15–95 % RH with condensation, IP67 | To be designed; the BMV080 is rated +15 to +65 °C with no condensation |
| Radio | LoRa 22 dBm; satellite (Kinéis) 400 MHz, 27 dBm | HaLow 802.11ah |
| Network | Sensors only send; mesh gateways relay, 2–10 km apart | Current plan: every node relays. Recommended: leaves plus relays |
| Spacing | Up to 300 m; up to 100 sensors per gateway | ≈100–300 m |
| Relay hardware | 50×25 cm panel, 6.8 kg, supercaps | Not yet designed |
| Gateway | One border gateway per ≈20 mesh gateways; PoE or solar; cellular | HaLow gateway with LTE-M or satellite |
| Lifetime | 10 years maintenance-free (some pages say 10–15) | Unknown |
| Size | 24×10×2 cm, 265 g | – |
| Price | Not published | Target: cheap |

- **Copy from Dryad:**
  - big panels only on relays;
  - a fully sealed IP67 node rated for condensing humidity;
  - NFC setup in the field and over-the-air updates;
  - a cloud dashboard or API;
  - satellite as a backhaul fallback.
- **Your advantage:**
  - Logging and trespass detection, which Dryad doesn't offer.
  - HaLow can carry a JPEG thumbnail or an audio clip as evidence; LoRa can't.
  - The BME690 can add basic fire and gas sensing.
- **A middle ground:** use LoRa for alerts and sensor readings, and HaLow only where photos or clips must be sent, or put both radios on relays only.

## Five changes before the first prototype

1. **Two node types.** Sleeping leaf nodes store data and send on a schedule. Relays and a gateway in canopy gaps or on poles get the large panels and storage. rimba's store-and-forward design fits this. With 802.11s mesh instead, leaves can sleep between scheduled check-ins (TWT) under a powered relay.
2. **Separate radio power path.** Feed the HaLow radio from storage through its own converter, with bulk capacitors for 209 mA bursts. Keep transmissions short and rare.
3. **Storage that tolerates heat.** Shade and vent the enclosure. Compare a 75 F bank with an LTO cell or a lithium-ion capacitor.
4. **BMV080 optional and power-gated.** Put it behind a load switch and take one reading an hour at most, only when storage is full, behind a vented window protected from condensation. Or leave it out of version one.
5. **Camera on confirmed events only.** Trigger photos from the chainsaw classifier, not from every wake, and send a thumbnail first. Decide whether daytime-only photos are acceptable, since night photos need infrared lighting.

## Conclusion: build cheap leaf nodes, power a few relays well

- **Leaf nodes** make up most of the network.
  - An ESP32-S3, T5838 wake mic, BME690 and a sleeping HaLow radio idle at about 90 µA and use roughly 30–60 mWh a day.
  - A panel of about 10×10 cm and a supercap or LTO cell can run them under the canopy.
  - They wake on a chainsaw-like sound or a timer, classify the sound, send a short message and go back to sleep.
- **Relay and gateway nodes** are few, placed in canopy gaps or on poles.
  - They keep the radio listening, about 2.4–3.3 Wh a day, so they need much larger panels and storage.
  - Dryad's Silvanet works the same way.
- **Your edge over Dryad** is chainsaw detection and photo evidence. Dryad shows that a battery-free supercap sensor can survive years in a forest.

### Next steps, in order

1. Confirm the AEM10941's real output limits and storage thresholds.
2. Build one leaf node and measure its false-wake rate at the real site.
3. Measure Edge Impulse inference energy and the energy per camera shot.
4. Then design the relay node.

## Still to verify

- **AEM10941:** output currents, storage voltage limits, and cold start below 20 W/m².
- **Camera:** current per photo, night and infrared options, and energy per HaLow upload.
- **Edge Impulse on the ESP32-S3:** inference time and energy; pins and PSRAM for the mic and camera together.
- **False wakes:** how often rain, wind, birds and insects trigger the T5838 in a real forest.
- **Cost and prior art:** cost per node, and a comparison with Rainforest Connection's Guardian and published chainsaw datasets.

## Weak points in the evidence

- **HaLow range:** one preprint and one student test. Neither used Morse Micro chips under canopy at full power.
- **Light:** two temperate sites only.
- **Datasheet figures:** most currents are typical values at 25 °C. Real boards and hot enclosures draw more.
- **rimba:** it changes fast. It is Draft 0.28, has no license yet, and hasn't chosen its link layer.
- **Dryad:** no public price or chip list.
- **Rejected claims:**
  - The relay reach figures (901 m and 1110 m).
  - KEMET's self-discharge times from its charts.
  - Subcanopy daily light below 300 Wh/m²/day.

## Sources

1. [teapotlaboratories/rimba](https://github.com/teapotlaboratories/rimba)
2. [Morse Micro MM6108 datasheet](https://docs.morsemicro.com/datasheets/mm6108-mf08651-us-data-sheet)
3. [MM8108 transmitter efficiency white paper](https://wballiance.com/wp-content/uploads/2025/07/MM8108-Transmitter-Efficiency-Whitepaper.pdf)
4. [HaLow NLoS range preprint](https://arxiv.org/abs/2605.17349)
5. [BFH Wi-Fi HaLow field test](https://zhaw.ch/storage/engineering/institute-zentren/isc/Dateienablage_News/BFH_Pr%C3%A4sentation_WifiHaLow_eng.pdf)
6. [Understory irradiance and PV study](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12694442/)
7. [Subcanopy light, Bode 2014](https://ib.berkeley.edu/labs/power/publications/Bode_2014_RemSensEnvir.pdf)
8. [Bosch BMV080 datasheet](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmv080-ds000.pdf)
9. [Bosch BME690 datasheet](https://romkey.com/_pages/datasheets/bosch-bme690.pdf)
10. [ESP32-S3 datasheet](https://documentation.espressif.com/esp32-s3_datasheet_en.html)
11. [KEMET supercap leakage note](https://www.mouser.com/pdfDocs/KEMETSupercap_Leakage_Selfdischarge-Q3FY18.pdf)
12. [TDK T5838 datasheet rev 1.2](https://www.farnell.com/datasheets/4761948.pdf)
13. [Dryad WF-4P Pro datasheet](https://www.dryad.net/_files/ugd/072dcb_deecacb08cc04691ac08beeb3ce27c09.pdf)
14. [Dryad wildfire sensor page](https://www.dryad.net/wildfiresensor)
15. [Dryad mesh gateway](https://www.dryad.net/meshgateway)
16. [Dryad border gateway](https://www.dryad.net/bordergateway)
17. [Gen-4-Pro news (WIoT)](https://wiot-group.com/think/en/news/dryad-gen-4-pro-silvanet-wildfire-sensor/)
