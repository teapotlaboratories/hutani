"""T121: Battery sheet redraw (from main's sheet; re-runnable). Usage: python3 battery.py [destdir=f2]. Netlist must stay identical."""
import sys, shutil; sys.path.insert(0, '.')
from redraw import Redraw
from sed import frame, norm_fields, text
import gfx
from notes2 import notes
D = sys.argv[1] if len(sys.argv) > 1 else 'f2'
SRC = '../../hardware/kicad/battery.kicad_sch'; DST = D + '/battery.kicad_sch'
shutil.copy(SRC, DST)
R = Redraw(DST, pwr_base=11500)
P = R.place; W = R.w; Fd = R.fld; G = lambda x, y, rot=0: R.pwr('GND', x, y, rot)

# ---------------- A. cell protection (frame 14,14 - 162,112)
P('J3', 27.94, 50.8, rot=0, mirror='y'); Fd('J3', 'top', dy=-3.81)
P('R11', 58.42, 30.48, rot=90); Fd('R11', 'above', dy=-0.25)
W('J3.1', (43.18, 50.8), (43.18, 30.48), 'R11.1')
R.pwr('VCELL', 43.18, 30.48); R.pwr('PWR_FLAG', 48.26, 30.48)
P('U3', 101.6, 45.72, rot=0, mirror=None); Fd('U3', 'top', dy=-4.0)
P('C23', 78.74, 45.72, rot=0); Fd('C23', 'left')
W('R11.2', (78.74, 30.48), 'C23.1', 'U3.5'); R.pwr('PWR_FLAG', 71.12, 30.48)
R.nc('U3', '4')
W('U3.6', (83.82, 48.26), (83.82, 91.44)); W('C23.2', (78.74, 48.26), (83.82, 48.26))
P('R12', 116.84, 48.26, rot=90); Fd('R12', 'above', dy=-0.25); W('U3.2', 'R12.1'); W('R12.2', (121.92, 48.26)); G(121.92, 48.26)
P('Q5', 101.6, 73.66, rot=0, mirror='x'); Fd('Q5', 'bottom', dx=-6.35, dy=4.1)
P('Q6', 137.16, 73.66, rot=180, mirror=None); Fd('Q6', 'bottom', dx=6.35, dy=4.1)
W('U3.1', 'Q5.6'); W('U3.3', 'Q5.4')
W((99.06, 58.42), (139.7, 58.42), 'Q6.6')
W((104.14, 60.96), (134.62, 60.96), 'Q6.4')
W('Q5.2', (101.6, 86.36), (137.16, 86.36), 'Q6.2')
W('Q5.3', (114.3, 73.66)); G(114.3, 73.66)
W('Q6.3', (124.46, 73.66)); G(124.46, 73.66)
W('Q5.1', (88.9, 73.66), (88.9, 91.44))
W('Q6.1', (149.86, 73.66), (149.86, 91.44))
W('J3.2', (38.1, 53.34), (38.1, 91.44), (149.86, 91.44))
R.pwr('PWR_FLAG', 55.88, 91.44, 180)
P('TP6', 48.26, 91.44, rot=0); Fd('TP6', 'top', dy=-2.5)

# ---------------- B. ship FET (frame 166,14 - 226,56)
P('Q13', 210.82, 33.02, rot=90, mirror=None); Fd('Q13', 'top', dy=-4.5)
R.pwr('VCELL', 195.58, 30.48); W((195.58, 30.48), 'Q13.3')
W('Q13.2', (226.06, 30.48)); R.pwr('VBAT', 226.06, 30.48)
W('Q13.1', (210.82, 43.18), (195.58, 43.18)); R.label('hierarchical_label', 'SDRV', 195.58, 43.18, 180)

# ---------------- C. battery NTC (frame 166,60 - 226,96)
P('J4', 220.98, 83.82, rot=0, mirror=None); Fd('J4', 'right')
W('J4.1', (195.58, 83.82)); R.label('hierarchical_label', 'TS', 195.58, 83.82, 180)
W('J4.2', (208.28, 86.36), (208.28, 91.44)); G(208.28, 91.44)

F = ''
N = lambda x, y, rows: notes(x, y, rows, size=1.0, pitch=1.9)[0]
F += frame(14, 14, 166, 118, 'Cell Protection') + N(16.5, 101.0, [
    ('Function', '1S protection the BQ25798 lacks: DW01A U3 drives two FS8205A (Q5, Q6) in the cell B− lead.'),
    ('Settings', 'trips fixed in the DW01A: overcharge 4.30 V, over-discharge 2.50 V, overcurrent 150 mV (p.2);'),
    ('', 'R11 100R / C23 100 nF / R12 1k as the typical circuit (PUOLOP DW01A p.3).'),
    ('Decision', 'cells off-board on wires through J3 (Q-5); enclosure planned for 2 × 18650 (owner 2026-12-04, T107).'),
    ('', 'J3 JST XH S2B-XH-A, 3 A, AWG 22 lead, so ICHG ≤ 2.5 A (F-9, T33).'),
    ('Check on board 1', 'trip points with a bench supply on J3 in place of the cells.')])
F += frame(170, 14, 250, 66, 'Ship FET') + N(172.5, 48.4, [
    ('Function', 'Q13 between VCELL and VBAT, gate on the charger SDRV pin.'),
    ('Settings', 'SFET_PRESENT = 1 at boot, SDRV_CTRL = 10 to switch off (F-4);'),
    ('', 'an input or the PWR button ends it (Rev C §7.3.12.2 p.50).'),
    ('Decision', 'external ship FET (owner 2026-11-21, Q-16, T25).'),
    ('Check on board 1', 'cell drain in ship mode.')])
F += frame(170, 70, 250, 118, 'Battery NTC') + N(172.5, 100.4, [
    ('Function', '10k B3435 NTC (MF52A103F3435) on J4.'),
    ('Settings', 'TS divider 5.23k/30.1k (charger sheet): no charge < 0 °C'),
    ('', 'or > 60 °C; JEITA_ISETH = suspend for 45–60 °C (F-11).'),
    ('Decision', 'NTC taped to the cells (owner 2026-11-21, T27).'),
    ('Check on board 1', 'TS voltage at room temperature.')])

# ---------------- D. cell-voltage ladder (frame 14,122 - 174,198)
def vy(v): return 194.0 - (v - 2.4) * 35.0
AX = 30.0; LX = 66.0
L = gfx.line(AX, vy(2.4), AX, vy(4.4), 0.15)
for i in range(11):
    v = 2.4 + 0.2 * i
    L += gfx.line(AX - 0.6, vy(v), AX, vy(v), 0.15) + text('%.1f' % v, AX - 1.4, vy(v) + 0.5, size=1.0, just='right bottom')
L += text('VCELL (V)', AX - 1.4, 126.4 - 2.6, size=1.0, italic=True, just='left bottom') if False else ''
TH = [(4.30, 'DW01A overcharge trip, FETs off (4.25 V min, p.2)'),
      (4.20, 'charge voltage VREG ≤ 4.2 V (F-2)'),
      (4.10, 'DW01A overcharge release'),
      (3.63, 'hold-off on: VSYS_SW switched on (P-9)'),
      (3.50, 'VSYSMIN: SYS held here with an input (Rev C p.39)'),
      (3.40, 'firmware clean shutdown, then ship mode (F-5)'),
      (3.32, 'hold-off off: hardware cut-off (P-9)'),
      (3.00, 'pre-charge ends, 71.4 % of VREG (Rev C p.41)'),
      (2.90, 'DW01A over-discharge release'),
      (2.50, 'DW01A over-discharge trip, FETs off (p.2)')]
for v, t in TH:
    L += gfx.line(AX, vy(v), LX - 1.0, vy(v), 0.15)
    L += text('%.2f V' % v, LX, vy(v) + 0.5, size=1.0, bold=True, just='left bottom')
    L += text(t, LX + 8.0, vy(v) + 0.5, size=1.0, italic=True, just='left bottom')
# hysteresis brackets, right of the descriptions
def brk(x, v0, v1, lab):
    o = gfx.line(x, vy(v0), x, vy(v1), 0.3) + gfx.line(x - 1.0, vy(v0), x, vy(v0), 0.3) + gfx.line(x - 1.0, vy(v1), x, vy(v1), 0.3)
    return o + text(lab, x + 1.4, vy((v0 + v1) / 2) + 0.5, size=1.0, italic=True, just='left bottom')
BX = 127.0
L += brk(BX, 2.50, 2.90, 'DW01A hysteresis 0.40 V')
L += brk(BX, 3.32, 3.63, 'hold-off hysteresis 0.31 V')
L += brk(BX, 4.10, 4.30, 'DW01A hysteresis 0.20 V')
L += text('cell voltage', AX + 1.6, vy(4.4) + 0.5, size=1.0, italic=True, just='left bottom')
F += frame(14, 122, 174, 198, 'Cell Voltage Thresholds') + L
R.add(F)
t = R.save()
open(DST, 'w').write(norm_fields(t))
print('saved', DST)
