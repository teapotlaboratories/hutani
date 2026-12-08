"""T121: Radio Power sheet redraw (from main's sheet; re-runnable). Usage: python3 radio_power.py [destdir=f2]. Netlist must stay identical."""
import sys, shutil; sys.path.insert(0, '.')
from redraw import Redraw
from sed import frame, norm_fields, text
import gfx
from notes2 import notes
D = sys.argv[1] if len(sys.argv) > 1 else 'f2'
SRC = '../../hardware/kicad/radio_power.kicad_sch'; DST = D + '/radio_power.kicad_sch'
shutil.copy(SRC, DST)
R = Redraw(DST, pwr_base=12500)
P = R.place; W = R.w; Fd = R.fld; G = lambda x, y, rot=0: R.pwr('GND', x, y, rot)

def buck(X, Y, U, Cin, Ren, L, Rt, Rb, Cff, Co1, Co2, TP, en, out):
    """TLV62569 rail drawn like the Power sheet: input left, EN from the left, output rail right."""
    P(U, X, Y, rot=0); Fd(U, 'top', dy=-4.6)
    R.pwr('VCC5V0_SYS', X - 27.94, Y - 12.7); W((X - 27.94, Y - 12.7), (X - 12.7, Y - 12.7), (X - 12.7, Y - 2.54), U + '.4')
    P(Cin, X - 20.32, Y - 10.16, rot=0); Fd(Cin, 'lc'); G(X - 20.32, Y - 7.62)
    W((X - 40.64, Y), U + '.1'); R.label('hierarchical_label', en, X - 40.64, Y, 180)
    P(Ren, X - 25.4, Y + 2.54, rot=0); Fd(Ren, 'lc', dy=0.3); G(X - 25.4, Y + 5.08)
    G(X, Y + 7.62)
    P(L, X + 17.78, Y - 2.54, rot=90); Fd(L, 'above', dy=-0.4); W(U + '.3', L + '.1')
    W(L + '.2', (X + 88.9, Y - 2.54))
    P(Rt, X + 27.94, Y, rot=0); Fd(Rt, 'rc'); P(Rb, X + 27.94, Y + 5.08, rot=0); Fd(Rb, 'rc'); G(X + 27.94, Y + 7.62)
    W(U + '.5', (X + 10.16, Y), (X + 10.16, Y + 2.54), (X + 27.94, Y + 2.54))
    P(Cff, X + 40.64, Y, rot=0); Fd(Cff, 'rc'); W(Cff + '.2', (X + 27.94, Y + 2.54))
    P(Co1, X + 53.34, Y, rot=0); Fd(Co1, 'rc'); G(X + 53.34, Y + 2.54)
    P(Co2, X + 68.58, Y, rot=0); Fd(Co2, 'rc'); G(X + 68.58, Y + 2.54)
    P(TP, X + 78.74, Y - 2.54, rot=0); Fd(TP, 'top', dy=-1.0)
    R.pwr('PWR_FLAG', X + 83.82, Y - 2.54); R.pwr(out, X + 88.9, Y - 2.54)

buck(73.66, 35.56, 'U10', 'C100', 'R100', 'L10', 'R101', 'R102', 'C101', 'C102', 'C103', 'TP20', 'C5_PWR_EN', 'VCC3V3_C5')
buck(73.66, 88.9, 'U11', 'C110', 'R110', 'L11', 'R111', 'R112', 'C111', 'C112', 'C113', 'TP21', 'HALOW_PWR_EN', 'VCC3V3_HALOW')

# ---------------- C. HaLow FEM 5 V switch (frame 184,14 - 283,84)
R.pwr('VCC5V0_SYS', 198.12, 30.48)
P('Q7', 233.68, 33.02, rot=90, mirror='y'); Fd('Q7', 'top', dy=-4.5)
W((198.12, 30.48), 'Q7.2')
P('C120', 205.74, 33.02, rot=180); Fd('C120', 'rc'); P('R120', 218.44, 33.02, rot=180); Fd('R120', 'rc')
W('C120.1', (205.74, 43.18), (233.68, 43.18)); W('R120.1', (218.44, 43.18))
P('R121', 233.68, 45.72, rot=0); Fd('R121', 'rc')
W('Q7.1', 'R121.1')
P('Q8', 231.14, 53.34, rot=0, mirror=None); Fd('Q8', 'right', dx=3)
G(233.68, 58.42)
W((205.74, 53.34), 'Q8.1'); R.label('hierarchical_label', 'HALOW_FEM_EN', 205.74, 53.34, 180)
P('R122', 213.36, 58.42, rot=0); Fd('R122', 'rc'); W((213.36, 53.34), 'R122.1'); G(213.36, 60.96)
W('Q7.3', (276.86, 30.48))
P('C121', 241.3, 33.02, rot=0); Fd('C121', 'rc'); G(241.3, 35.56)
P('C122', 256.54, 33.02, rot=0); Fd('C122', 'rc'); G(256.54, 35.56)
P('TP22', 266.7, 30.48, rot=0); Fd('TP22', 'top', dy=-1.0); R.pwr('PWR_FLAG', 271.78, 30.48); R.pwr('VDD_FEM', 276.86, 30.48)

F = ''
N = lambda x, y, rows: notes(x, y, rows, size=1.0, pitch=1.9)[0]
F += frame(14, 14, 180, 64, 'ESP32-C5 3.3 V') + N(16.5, 52.6, [
    ('Function', 'VCC3V3_C5 for the ESP32-C5 module; off at boot: R100 100k holds EN low until C5_PWR_EN (pin 63, GPIO0_A4).'),
    ('Settings', '0.6 V × (1 + 453k/100k) = 3.318 V (VFB 0.6 V, TLV62569 p.4); 2 A buck for a 313 mA TX peak.'),
    ('Decision', 'one TLV62569 per radio, GPIO-enabled, 100k pull-down (owner 2026-11-20).'),
    ('Check on board 1', 'C5 TX current and VCC3V3_C5 ripple during TX.')])
F += frame(14, 68, 180, 118, 'HaLow 3.3 V') + N(16.5, 106.2, [
    ('Function', 'VCC3V3_HALOW (HT-HC01 VBAT + VDD_IO); off at boot: R110 100k holds EN low until HALOW_PWR_EN (pin 104).'),
    ('Settings', '0.6 V × (1 + 453k/100k) = 3.318 V; HT-HC01 VDD range 3.0–3.6 V.'),
    ('Check on board 1', 'listen and TX current (Heltec: 32 mA listen, 51 mA max TX).')])
F += frame(184, 14, 283, 84, 'HaLow FEM 5 V') + N(186.5, 69.0, [
    ('Function', 'Q7 AO3401A high-side switch: VCC5V0_SYS → VDD_FEM (VFEM 5 V).'),
    ('Settings', 'HALOW_FEM_EN high → Q8 on → Q7 gate low through R121;'),
    ('', 'R120 holds Q7 off; R122 + pin pull-down keep it off at boot (pin 2, T118).'),
    ('Check on board 1', '5 V dip at Q7 turn-on (T117 N2); TX current on VDD_FEM.')])

# ---------------- D. rail table (frame 14,122 - 174,166)
rows = [['Rail', 'Enable (RV1106 pin)', 'At boot', 'Listen', 'TX peak', 'Source'],
        ['VCC3V3_C5', 'C5_PWR_EN (63, GPIO0_A4)', 'off, R100', 'RX 87 mA', '313 mA', 'C5 datasheet T6-4 p.33, T6-9 p.35'],
        ['VCC3V3_HALOW', 'HALOW_PWR_EN (104, GPIO2_B1)', 'off, R110', '32 mA', '51 mA max', 'Heltec T3.2.4.2 p.13 / T3.2.4.1 p.12'],
        ['VDD_FEM 5 V', 'HALOW_FEM_EN (2, GPIO3_C4)', 'off, R122', '17 mA', '400 mA max', 'Heltec T3.2.4.2 p.13 / T3.2.4.1 p.12'],
        ['VCC3V3_GPS', 'GPS_PWR_EN (4, GPIO3_C6)', 'off, R200', '26 mA', '100 mA', 'ATGM336H p.8 / p.11 (GPS sheet)']]
tb, th = gfx.grid_table(17.0, 126.0, [22.0, 38.0, 14.0, 14.0, 16.0, 50.0], rows, row_h=4.0, size=1.0)
F += tb + N(17.0, 126.0 + th + 3.4, [
    ('Note', 'currents from the module datasheets via docs/power-budget.md (HaLow TX: MCS0, 27 dBm, 1 MHz);'),
    ('', 'none measured yet. Firmware duty-cycles the radios (F-6): all listening ≈ 1.19 W.')])
F += frame(14, 122, 174, 158, 'Radio Rails')

# ---------------- E. FEM enable chain (frame 184,88 - 283,162)
bx = lambda y, L: gfx.box(196.0, y, 271.0, y + 7.0, L, size=1.0)
E = bx(92.0, ['RV1106 pin 2 GPIO3_C4', 'HALOW_FEM_EN high'])
E += gfx.arrow(233.5, 99.0, 233.5, 102.0) + bx(102.0, ['Q8 AO3400A on', 'pulls the far end of R121 to GND'])
E += gfx.arrow(233.5, 109.0, 233.5, 112.0) + bx(112.0, ['Q7 AO3401A gate low (R120 100k vs R121 10k)', 'C120 10 nF G-S: gate RC 100 µs with R121'])
E += gfx.arrow(233.5, 119.0, 233.5, 122.0) + bx(122.0, ['VDD_FEM = VCC5V0_SYS (5.04 V)', 'HT-HC01 front end powered'])
F += E + N(186.5, 134.4, [
    ('Default', 'GPIO low or floating at boot: Q8 off, R120 holds'),
    ('', 'Q7 gate at 5 V, FEM off.'),
    ('Decision', 'VFEM must be 5 V (HT-HC01 V2), so it comes from'),
    ('', 'the 5 V bus through its own switch (owner 2026-11-20).')])
F += frame(184, 88, 283, 150, 'FEM Enable Chain')
R.add(F)
t = R.save()
open(DST, 'w').write(norm_fields(t))
print('saved', DST)
