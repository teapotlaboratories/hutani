"""Hutani leaf-node energy model (TODO U10). Every figure is cited in docs/power-budget.md.
DS = datasheet in hardware/datasheets/ (page given). EST = estimate, to be replaced by a chosen part or a measurement.
All energies are referred to the storage capacitor (LIC), in joules per day.
Run: python3 docs/calc/energy_model.py"""
DAY = 86400.0
V_LIC = 3.15                 # mid-window storage voltage, (3.8 + 2.5) / 2 (EST, for linear/quiescent terms)

# --- conversion from storage to rails (regulators not chosen yet: U11) ---
ETA_3V3 = 0.90               # buck-boost LIC -> 3.3 V at mA loads (EST)
ETA_3V3_SLEEP = 0.80         # same converter at ~10 uA load (EST: needs a nA-Iq part)
IQ_3V3 = 1e-6                # its quiescent current, A from storage (EST)
ETA_1V8 = 0.60               # AEM10941 LVOUT 1.8 V (buck + LDO) at 20 uA (EST, DS p.19 Fig.10 to be read)
ETA_5V = 0.85                # boost LIC -> 5.0 V VFEM at 0.4 A, on only while sending (EST)
I_AEM = 0.6e-6               # AEM10941 quiescent, LDOs on (DS p.17; 400/600 nA)
I_LIC_LEAK = 5e-6            # LIC1335Q3R8257 72 h leakage (CDA DS 2022 p.2)
I_MISC = 0.5e-6              # board and capacitor leakage not listed below (EST); U17.6
I_DIV = V_LIC / 15.1e6 + V_LIC / 10e6   # VLIC_SENSE R208+R209 10M+5.1M; R303 10M on STATUS[0] (high = BATT); U17.6
I_SW_OFF = 0.1e-6            # TPS61023 shutdown 0.1 uA (TI_TPS61023 p.1), from storage
I_AEMDIV = 77e-9             # AEM R1-R4 divider, RT 48.2 MOhm at 3.7 V; H-18
I_LVL = 5e-6                 # 5x SN74LV1T34 max at 25 C, 1 uA each (TI DS p.6; 10 uA each at 125 C); H-21

def J3(i_a, t_s, v=3.3, eta=ETA_3V3): return v * i_a * t_s / eta
def J5(i_a, t_s): return 5.0 * i_a * t_s / ETA_5V

# --- loads (DS figures, typical, 25 C) ---
S3_DEEP = 8e-6               # ESP32-S3 deep sleep, RTC periph on (DS p.68 T5-10)
S3_240 = 66.2e-3             # 240 MHz dual core running (DS p.67)
S3_80 = 33.1e-3              # 80 MHz dual core running (DS p.67)
MIC_AAD = 20e-6              # T5848 AAD A, CLK off (DS p.6); same as T5838 (DS p.6 T5); H-15
MIC_LPM = 120e-6             # T5838 low-power mode (DS p.6 T3)
BME_SLEEP = 0.11e-6          # BME690 sleep (DS p.3)
BME_SCAN_J = 3.3 * 3.1e-3 * 10.8   # one standard gas scan: 3.1 mA, 10.8 s (DS p.3)
RTC = 0.055e-6               # AB1805 timekeeping, XT mode (AB18X5 user guide p.23); H-16
HL_OFF = 3 * 10e-9           # HaLow rail switched off (H-32): 3x TPS22917 ISD 10 nA typ, 100 nA max (TI_TPS22917 p.6)
EXP = 0.9e-6                 # TCA9534 standby, outputs low: 0.9 uA typ, 4 uA max (TI_TCA9534 p.7)
HL_LISTEN = (26e-3, 17e-3)   # (VBAT 3.3 V, VFEM 5 V LNA) 1 MHz listen (DS p.13 T3.2.4.2)
HL_TX27 = (45e-3, 390e-3)    # MCS0 27 dBm 1 MHz (DS p.12 T3.2.4.1); no table below 23 dBm
CAM_W = 0.140                # OV2640 UXGA compressed, 15 fps (DS v2.2 p.1)
BMV_J = 2.2                  # BMV080 per reading incl. start-up (DS p.13 T6: 0.6 mW x 3600 s) (EST)
BMV_T = 11.0                 # S3 awake per reading: 1.9 s start-up + ~9 s measure (EST from DS p.10, p.13)

# --- owner-accepted inputs (2026-12-08, docs/requirements.md E-1..E-7) ---
WAKES, ALERTS, PHOTOS, BMV_N, BME_N, BME_SCANS, UPLOADS = 20, 2, 5, 8, 96, 24, 6
T_CLASSIFY = 3.0             # s awake per wake: capture + Edge Impulse inference (EST)
T_BOOT = 0.15                # s per timer wake from deep sleep (EST)
T_LINK = 3.0              # s HaLow join + DHCP + bundle exchange, radio listening (EST, big unknown)
RATE = 150e3                 # bit/s effective at MCS0 1 MHz, PHY 333 kbit/s (DS p.14 T3.3.1) (EST)
B_ALERT, B_BATCH, B_THUMB, B_FULL = 300, 2000, 5000, 80000   # bytes (EST)
T_CAM = 1.5                  # s camera on: power-up, auto-exposure, one JPEG (EST)

def link(nbytes, t_link=T_LINK):
    t_tx = nbytes * 8 / RATE
    radio = J3(HL_LISTEN[0], t_link) + J5(HL_LISTEN[1], t_link) + J3(HL_TX27[0], t_tx) + J5(HL_TX27[1], t_tx)
    return radio + J3(S3_80, t_link + t_tx)

def day(full_photos=True, t_link=T_LINK):
    sleep_3v3 = 3.3 * (S3_DEEP + BME_SLEEP + RTC + HL_OFF + EXP + I_LVL) / ETA_3V3_SLEEP * DAY
    sleep_1v8 = 1.8 * MIC_AAD / ETA_1V8 * DAY
    fixed = V_LIC * (I_AEM + I_LIC_LEAK + I_MISC + IQ_3V3 + I_AEMDIV + I_DIV + I_SW_OFF) * DAY
    e = {
        'sleep (MCU, mic AAD, sensors, radio off)': sleep_3v3 + sleep_1v8,
        'quiescent + LIC leakage + misc': fixed,
        'chainsaw wakes + classify': WAKES * (J3(S3_240, T_CLASSIFY) + 1.8 * MIC_LPM * T_CLASSIFY / ETA_1V8),
        'alerts sent': ALERTS * link(B_ALERT, t_link),
        'BME690 readings + gas scans': BME_N * J3(S3_80, T_BOOT) + BME_SCANS * (BME_SCAN_J / ETA_3V3 + J3(S3_80, T_BOOT)),
        'batch uploads': UPLOADS * link(B_BATCH, t_link),
        'BMV080 readings': BMV_N * (BMV_J / ETA_3V3 + J3(S3_80, BMV_T)),
        'photos (capture + upload)': PHOTOS * (CAM_W * T_CAM / ETA_3V3 + J3(S3_240, T_CAM)
                                               + link(B_THUMB + (B_FULL if full_photos else 0), t_link)),
    }
    return e

def harvest(wh_m2, area=0.01, eta_pv=0.15, derate=0.80, eta_boost=0.85):
    """J/day into the LIC. eta_boost: AEM10941 DS p.14 Fig.3 (85-90 % at 0.1-1 mA, 1.5-3 V SRC)."""
    return wh_m2 * area * eta_pv * derate * eta_boost * 3600

def usable(c_f, vmax=3.70, vmin=2.65): return 0.5 * c_f * (vmax ** 2 - vmin ** 2)   # AEM VOVCH / VOVDIS, H-18

if __name__ == '__main__':
    mwh = lambda j: j / 3.6
    for label, full in (('full photos', True), ('thumbnails only', False)):
        e = day(full); tot = sum(e.values())
        print('== Daily energy, %s: %.0f J = %.1f mWh' % (label, tot, mwh(tot)))
        for k, v in sorted(e.items(), key=lambda kv: -kv[1]):
            print('   %-42s %6.1f J  %5.1f mWh  %4.1f %%' % (k, v, mwh(v), 100 * v / tot))
    idle = sum(list(day().values())[:2])
    print('Idle only: %.1f J/day = %.1f mWh = %.1f uA average at %.2f V' % (idle, mwh(idle), idle / DAY / V_LIC * 1e6, V_LIC))
    for ts in (3.0, 10.0):
        print('Connection %4.1f s: total %.0f J/day (full photos)' % (ts, sum(day(True, ts).values())))
    print('== Harvest (10x10 cm poly-Si, 15 % x 0.8 low-light x 0.85 boost)')
    for name, h in (('typical 100 Wh/m2', 100), ('worst 15 Wh/m2', 15)):
        print('   %-18s %6.0f J/day = %5.1f mWh' % (name, harvest(h), mwh(harvest(h))))
    print('== Storage 3.70 -> 2.65 V (H-18)')
    full_day = sum(day(True).values()); thumb_day = sum(day(False).values())
    for name, c in (('250 F nominal', 250), ('200 F (-20 % tol.)', 200), ('125 F (-20 C, -50 %)', 125)):
        print('   %-22s %6.0f J  autonomy %.1f d (full) / %.1f d (thumbs) / %.1f d (idle only)'
              % (name, usable(c), usable(c) / full_day, usable(c) / thumb_day, usable(c) / idle))
    worst = harvest(15)
    print('Worst-day balance: harvest %.0f J - idle %.0f J = %.0f J left for activity' % (worst, idle, worst - idle))
