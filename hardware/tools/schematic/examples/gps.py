"""T121: GPS sheet redraw (from main's sheet; re-runnable; argv[1] = destination project dir, default f3)."""
import sys; sys.path.insert(0, '.')
from f3lib import start, finish, frame, wrap, nblock, link
import gfx
R = start('gps.kicad_sch', 7)
P = R.place; W = R.w; Fd = R.fld; G = lambda x, y, rot=0: R.pwr('GND', x, y, rot)
HL = 'hierarchical_label'

# ---------------- GPS power: U21 ME6211 (frame 14,44 - 118,104)
y = 60.96
R.pwr('VSYS', 22.86, y)
P('U21', 58.42, y + 2.54); Fd('U21', 'top', dy=-6.35)
W((22.86, y), 'U21.1'); P('C200', 30.48, y + 2.54, rot=0); Fd('C200'); G(30.48, y + 5.08)
G(58.42, y + 10.16)
W('U21.3', (43.18, y + 2.54), (43.18, 76.2), (33.02, 76.2)); R.label(HL, 'GPS_PWR_EN', 33.02, 76.2, 180)
P('R200', 43.18, 78.74, rot=0); Fd('R200'); G(43.18, 81.28)
W('U21.5', (109.22, y)); R.pwr('VCC3V3_GPS', 109.22, y)
P('C201', 71.12, y + 2.54, rot=0); Fd('C201'); G(71.12, y + 5.08)
P('C202', 83.82, y + 2.54, rot=0); Fd('C202'); G(83.82, y + 5.08)
P('TP23', 99.06, y)

# ---------------- receiver (frame 122,44 - 285,132)
UX, UY = 210.82, 88.9
P('U20', UX, UY); Fd('U20', 'top', dy=-15.24)
W('U20.8', (190.5, 78.74)); R.pwr('VCC3V3_GPS', 190.5, 78.74)
yb = 81.28
R.pwr('VSYS', 129.54, yb); P('U22', 157.48, yb); Fd('U22', 'top', dy=-3.81)
W((129.54, yb), 'U22.3'); P('C203', 134.62, yb + 2.54, rot=0); Fd('C203'); G(134.62, yb + 5.08)
G(157.48, yb + 7.62)
W('U22.2', 'U20.6'); P('C204', 175.26, yb + 2.54, rot=0); Fd('C204'); G(175.26, yb + 5.08)
# antenna: J20 -> RF_IN, L20 feeds VCC_RF bias
yr = 99.06
P('J20', 175.26, yr); Fd('J20', 'left', dx=-3.81)
G(175.26, yr + 5.08)
P('L20', 190.5, 96.52, rot=0); Fd('L20', 'left', dy=-1.27)
W('J20.1', (195.58, yr), (195.58, 96.52), 'U20.11')
W('L20.1', 'U20.14')
for num, name in (('2', 'GPS_TXD'), ('3', 'GPS_RXD'), ('4', 'GPS_PPS')):
    p = R.p('U20', num); W('U20.' + num, (236.22, p[1])); R.label(HL, name, 236.22, p[1], 0)
W('U20.1', 'U20.12'); G(UX, R.p('U20', '10')[1])

# ---------------- link to the SoC + settings (frame 14,14 - 285,40)
F = frame(14, 14, 285, 40, 'GPS Link to the SoC')
d, yb = link(17.78, 116.84, 17.78, ['RV1106', 'UART3 M1'], ['ATGM336H', '+ ME6211'], [
    ('GPS_TXD: TXD0 to pin 87 (UART3_RX)', '<'), ('GPS_RXD: pin 89 (UART3_TX) to RXD0', '>'),
    ('GPS_PPS: 1PPS to pin 91 (GPIO1_C4)', '<'), ('GPS_PWR_EN: pin 4 (GPIO3_C6) to U21 CE', '>')], bw=15.24, pitch=4.06)
F += d
tb, th = gfx.grid_table(124.46, 17.78, [22, 50, 26], [
    ['Setting', 'Value', 'Source'],
    ['UART', '9600 bps 8N1 default (4800-115200)', 'manual p.9'],
    ['Protocol', 'NMEA0183 4.1', 'manual p.9'],
    ['Update rate', '1 Hz default, 5 Hz max', 'manual p.9'],
    ['1PPS', 'rising edge aligned to UTC', 'manual p.4 sec. 1.7']], row_h=3.5, size=1.0, vc=True)
F += tb

# ---------------- existing frames with structured notes
F += frame(14, 44, 118, 104, 'GPS Power')
F += nblock(17, 87, [('Function', ['U21 ME6211C33: 3.3 V for the receiver from VSYS.']),
                     ('Settings', ['GPS_PWR_EN high = on; R200 100k keeps it off at boot. Ripple under 50 mVpp (ATGM336H-5N manual sec. 2.8 p.13).'])],
            n=84, pitch=1.9)[0]
F += frame(122, 44, 285, 132, 'ATGM336H GNSS Receiver')
F += nblock(125, 115, [('Function', ['ATGM336H-5NR32-G: VCC 2.7-3.6 V, 26 mA at 3.3 V; VBAT 1.5-3.6 V keeps the RTC and SRAM for a hot start (manual p.7-8). '
                                     'U22 XC6206P332 feeds VBAT from VSYS, so the backup stays up while U21 is off. NMEA on UART0, 1PPS to an SoC GPIO.']),
                       ('Settings', ['Active antenna on J20: VCC_RF 3.3 V bias through L20 47 nH, antenna gain 15-30 dB (sec. 2.7.1 p.10), short-circuit limit 50 mA (p.8).'])],
             n=120, pitch=1.9)[0]

# ---------------- decisions (frame 14,136 - 174,196)
F += frame(14, 136, 174, 168, 'GPS Decisions and Board-1 Checks')
F += nblock(17, 141, [('Decision', [
    'ATGM336H-5NR32-G (C49233943): a cheap LCSC module, GPS + BDS + GLONASS with 1PPS. It replaces the original ESP32 (owner 2026-11-20; H-12, N-8, N-9).',
    'Second source ATGM336H-5N31 (C90770), same pinout (5N manual p.10). External active antenna on U.FL (owner, Q-11).',
    'Own LDO, off at boot (P-6): power the GPS off between fixes; the XC6206 keeps the backup alive (10 uA) for hot starts of 1 s or less (H-12, p.8-9).']),
    ('Check on board 1', ['Active-antenna current (estimated 10 mA; module limit 50 mA) and time to first fix. Peak supply 100 mA (5N manual p.11).'])],
    n=135, pitch=1.9)[0]
finish(R, F)
