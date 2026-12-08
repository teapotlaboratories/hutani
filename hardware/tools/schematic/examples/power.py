"""T121b: Power sheet redraw (from main's sheet; re-runnable). Usage: python3 power.py [destdir=f2].
Boost, power-up sequence chart, four TLV62569 rails, power tree. Netlist must stay identical."""
import sys, shutil, math; sys.path.insert(0, '.')
from redraw import Redraw
from sed import frame, norm_fields, text
import gfx
from notes2 import notes
D = sys.argv[1] if len(sys.argv) > 1 else 'f2'
SRC = '../../hardware/kicad/power.kicad_sch'; DST = D + '/power.kicad_sch'
shutil.copy(SRC, DST)
R = Redraw(DST, pwr_base=12000)
P = R.place; W = R.w; Fd = R.fld; G = lambda x, y, rot=0: R.pwr('GND', x, y, rot)
FR = lambda r: Fd(r, 'right', dy=-0.635)      # reference/value centred on the part, right side
FL = lambda r: Fd(r, 'left', dy=-0.635)
F = ''

# ---------------- A. 5 V boost (frame 14,14 - 176,72)
FR = lambda r: Fd(r, 'rc'); FL = lambda r: Fd(r, 'lc')
X, Y = 91.44, 41.91                     # U4: left pins x 81.28, right pins x 101.6; SW/VOUT at y 34.29
P('U4', X, Y, rot=0); Fd('U4', 'top', dy=-10.2)
R.pwr('VSYS_SW', 20.32, 34.29)
P('C24', 25.4, 36.83, rot=0); Fd('C24', 'rc', dy=0.15); G(25.4, 39.37)
P('C25', 40.64, 36.83, rot=0); FR('C25'); G(40.64, 39.37)
P('L2', 55.88, 34.29, rot=90); Fd('L2', 'above', dy=-0.4)
W((20.32, 34.29), 'L2.1'); W('L2.2', 'U4.11')
P('R13', 66.04, 36.83, rot=0); FL('R13'); W('R13.2', (66.04, 44.45), 'U4.1')
P('C26', 76.2, 36.83, rot=0); FL('C26'); W('C26.2', (76.2, 41.91), 'U4.10')
W('U4.9', (58.42, 46.99)); R.pwr('VSYS_SW', 58.42, 46.99, 90)
P('R18', 73.66, 49.53, rot=0); FL('R18'); W('R18.2', (73.66, 52.07), (78.74, 52.07), (78.74, 49.53), 'U4.7')
G(X, 54.61)
W('U4.6', (104.14, 34.29), (104.14, 21.59), (172.72, 21.59))
R.pwr('VCC5V0_SYS', 104.14, 21.59)
for i, c in enumerate(('C30', 'C31', 'C32', 'C33')):
    P(c, 111.76 + 15.24 * i, 24.13, rot=0); FR(c); G(111.76 + 15.24 * i, 26.67)
P('TP7', 172.72, 21.59, rot=0); Fd('TP7', 'lc', dy=-3.0)
P('R15', 167.64, 24.13, rot=0); FR('R15'); W('R15.2', (167.64, 39.37)); W('U4.3', (167.64, 39.37))
P('R16', 167.64, 41.91, rot=0); FR('R16'); G(167.64, 44.45)
P('C27', 106.68, 52.07, rot=0); FR('C27'); W('U4.2', 'C27.1'); G(106.68, 54.61)
P('R14', 121.92, 49.53, rot=0); FR('R14'); W('U4.8', 'R14.1'); G(121.92, 52.07)
P('R17', 137.16, 46.99, rot=0); FR('R17'); W('U4.4', 'R17.1'); P('C28', 137.16, 52.07, rot=0); FR('C28'); G(137.16, 54.61)
P('C29', 152.4, 46.99, rot=0); FR('C29'); W('R17.1', 'C29.1'); G(152.4, 49.53)
n, _ = notes(16.5, 61.7, [
    ('Function', 'TPS61089 boost: VSYS_SW (3.0–4.2 V, after the hold-off) → VCC5V0_SYS for every regulator on this sheet and the radio rails.'),
    ('Settings', 'VOUT 5.04 V (R15/R16 316k/100k); ILIM R14 180k = switch limit ≥ 4.92 A (worklog T6); EN held high by R18.'),
    ('Decision', '5 V system bus (owner 2026-11-20); two conversion stages cost about 0.1 W (power-budget.md, finding 5).'),
    ('Sizing', '5 V worst case 1.07 A (HaLow TX + C5 TX + SoC peaks); sized for 1.8 A out at 3.0 V in.')], size=1.0, pitch=1.6)
F += frame(14, 14, 176, 68, '5 V System Boost') + n

# ---------------- B. power-up sequence chart (frame 180,14 - 285,72)
ax, m = gfx.axes(197.0, 20.0, 80.0, 25.0, (0, 60), (0, 1.0),
                 [(0, '0'), (10, '10'), (20, '20'), (30, '30'), (40, '40'), (50, '50'), (60, '60 ms')],
                 [(0, '0'), (0.5, '0.5'), (1.0, '1')], '', 'EN / 5 V', xgap=1.6, ygap=1.6)
F += ax
for tau, dash in ((1.0, False), (10.0, False), (44.0, True)):
    pts = [(t, 1 - math.exp(-t / tau)) for t in [0, 0.25, 0.5, 1, 1.5, 2, 3, 4, 6, 8, 12, 16, 20, 25, 30, 35, 40, 45, 50, 55, 60]]
    F += gfx.plot(m, pts, 0.25, dash)
x1, y1 = m(8.0, 1.0); F += text('VDD_0V9  τ 1 ms', x1, y1 + 2.4, size=1.0, just='left bottom')
x2, y2 = m(24.0, 1 - math.exp(-2.4)); F += text('VCC_DDR, VCC_1V8  τ 10 ms', x2, y2 + 2.6, size=1.0, just='left bottom')
x3, y3 = m(36.0, 1 - math.exp(-36 / 44)); F += text('VCC_3V3  τ 44 ms (dashed)', x3, y3 + 3.2, size=1.0, just='left bottom')
n, _ = notes(182.5, 52.4, [
    ('Rule', 'RV1106 HDG V1.1 §2.2.1: VDD_0V9/VDD_ARM, then VCC_1V8 + VCC_DDR,'),
    ('', 'then VCC_3V3; steps > 1 ms apart, soft-start > 100 µs.'),
    ('Settings', 'each EN rises through an RC from VCC5V0_SYS (1 − e^(−t/τ));'),
    ('', 'τ is the RC constant, not a measured delay.'),
    ('Check on board 1', 'scope the EN pins and rails.')], size=1.0, pitch=1.9)
F += frame(180, 14, 285, 68, 'Power-up Sequence') + n

# ---------------- C. TLV62569 rails (frames 40 mm tall)
def buck(X, Y, U, Cin, Ren, Cen, L, Rt, Rb, Cff, Co, TP, out):
    P(U, X, Y, rot=0); Fd(U, 'top', dy=-4.6)
    R.pwr('VCC5V0_SYS', X - 40.64, Y - 12.7); W((X - 40.64, Y - 12.7), (X - 12.7, Y - 12.7), (X - 12.7, Y - 2.54), U + '.4')
    P(Ren, X - 40.64, Y - 10.16, rot=0); FL(Ren); W(Ren + '.2', (X - 40.64, Y), U + '.1')
    P(Cin, X - 27.94, Y - 10.16, rot=0); FR(Cin); G(X - 27.94, Y - 7.62)
    P(Cen, X - 20.32, Y + 2.54, rot=0); FR(Cen); G(X - 20.32, Y + 5.08)
    G(X, Y + 7.62)
    P(L, X + 15.24, Y - 2.54, rot=90); Fd(L, 'above', dy=-0.4); W(U + '.3', L + '.1')
    P(Rt, X + 25.4, Y, rot=0); FR(Rt); P(Rb, X + 25.4, Y + 5.08, rot=0); FR(Rb); G(X + 25.4, Y + 7.62)
    W(U + '.5', (X + 10.16, Y), (X + 10.16, Y + 2.54), (X + 25.4, Y + 2.54))
    P(Cff, X + 20.32, Y, rot=0); Fd(Cff, 'bottom', dy=2.6)
    P(Co, X + 38.1, Y, rot=0); FR(Co); G(X + 38.1, Y + 2.54)
    W(L + '.2', (X + 60.96, Y - 2.54))
    P(TP, X + 50.8, Y - 2.54, rot=0); Fd(TP, 'top', dy=-1.0)
    R.pwr('PWR_FLAG', X + 55.88, Y - 2.54); R.pwr(out, X + 60.96, Y - 2.54)

def railnotes(x, Y, rows):
    if len(rows) > 2: return notes(x, Y + 15.1, rows, size=1.0, pitch=1.75)[0]
    return notes(x, Y + 15.25, rows, size=1.0, pitch=1.9)[0]
Y1, Y2 = 91.44, 139.7
buck(66.04, Y1, 'U5', 'C50', 'R50', 'C51', 'L5', 'R51', 'R52', 'C52', 'C53', 'TP15', 'VDD_0V9')
P('R19', 129.54, Y1 - 2.54, rot=90); Fd('R19', 'below')
W('R19.2', (139.7, Y1 - 2.54)); R.pwr('PWR_FLAG', 134.62, Y1 - 2.54); R.pwr('VDD_ARM', 139.7, Y1 - 2.54)
F += frame(14, 72, 147, 117, 'VDD_0V9 / VDD_ARM') + railnotes(16.5, Y1, [
    ('Settings', '0.6 V × (1 + 51k/100k) = 0.906 V; EN R50 100k · C51 10 nF, τ 1 ms.'),
    ('Load', 'RV1106 core (+ VDD_ARM via R19 0R); 1.085 A heavy-IPC peak (Rockchip report, power-budget.md).'),
    ('Decision', 'a 2 A TLV62569 per rail (owner 2026-11-20); EA3036C 1 A/ch (p.1) < 1.6 + 0.5 A peaks.'),
    ('Check on board 1', 'VDD_ARM at the SoC ≥ 0.85 V under CPU load (T117 S3).')])
buck(203.2, Y1, 'U6', 'C60', 'R60', 'C61', 'L6', 'R61', 'R62', 'C62', 'C63', 'TP16', 'VCC_DDR')
F += frame(151, 72, 285, 117, 'VCC_DDR') + railnotes(153.5, Y1, [
    ('Settings', '0.6 V × (1 + 124k/100k) = 1.344 V; EN R60 100k · C61 100 nF, τ 10 ms.'),
    ('Load', 'RV1106 DDR supply; 242.5 mA heavy-IPC peak (Rockchip report).')])
buck(66.04, Y2, 'U7', 'C70', 'R70', 'C71', 'L7', 'R71', 'R72', 'C72', 'C73', 'TP17', 'VCC_1V8')
F += frame(14, 120, 147, 160, 'VCC_1V8') + railnotes(16.5, Y2, [
    ('Settings', '0.6 V × (1 + 200k/100k) = 1.800 V; EN R70 100k · C71 100 nF, τ 10 ms.'),
    ('Load', 'RV1106 1.8 V IO and analogue (FB601); 38.9 mA peak (Rockchip report).')])
buck(203.2, Y2, 'U8', 'C80', 'R80', 'C81', 'L8', 'R81', 'R82', 'C82', 'C83', 'TP18', 'VCC_3V3')
F += frame(151, 120, 285, 160, 'VCC_3V3') + railnotes(153.5, Y2, [
    ('Settings', '0.6 V × (1 + 453k/100k) = 3.318 V; EN R80 200k · C81 220 nF, τ 44 ms.'),
    ('Load', 'RV1106 IO, microSD, expansion 3.3 V; SoC 94.4 mA peak (Rockchip report).')])

# ---------------- D. power tree (frame 14,164 - 174,198)
T = ''
T += gfx.box(16.5, 167.5, 36.5, 175.5, ['18650 1S', '3.0–4.2 V'], size=1.0)
T += gfx.arrow(36.5, 171.5, 40.5, 171.5)
T += gfx.box(40.5, 167.5, 60.5, 175.5, ['BQ25798', 'VSYS'], size=1.0)
T += gfx.arrow(60.5, 171.5, 64.5, 171.5)
T += gfx.box(64.5, 167.5, 88.5, 175.5, ['Hold-off', 'on 3.63 / off 3.32 V'], size=1.0)
T += gfx.arrow(88.5, 171.5, 92.5, 171.5)
T += gfx.box(92.5, 167.5, 108.5, 175.5, ['TPS61089', '5.04 V'], size=1.0)
T += gfx.line(108.5, 171.5, 111.5, 171.5) + gfx.line(111.5, 168.0, 111.5, 191.6)
outs = ['VDD_0V9 0.906 V (+ VDD_ARM)', 'VCC_DDR 1.344 V', 'VCC_1V8 1.800 V', 'VCC_3V3 3.318 V',
        'VCC3V3_C5 (C5_PWR_EN)', 'VCC3V3_HALOW (HALOW_PWR_EN)', 'VDD_FEM 5 V (HALOW_FEM_EN)']
for i, o in enumerate(outs):
    yy = 168.0 + 3.93 * i
    T += gfx.arrow(111.5, yy, 115.0, yy, head=0.8) + text(o, 116.0, yy + 0.5, size=1.0, just='left bottom')
T += gfx.line(50.5, 175.5, 50.5, 180.0) + gfx.arrow(50.5, 180.0, 50.5, 182.0, head=0.8)
T += gfx.box(40.5, 182.0, 66.5, 189.0, ['ME6211 LDO', 'VCC3V3_GPS (GPS sheet)'], size=1.0)
n, _ = notes(16.5, 193.6, [('Context', 'all listening ≈ 1.19 W from the battery; a 2–3.5 W panel covers 19–33 % (power-budget.md).')], size=1.0)
F += frame(14, 164, 174, 196.5, 'Power Tree') + T + n
R.add(F)
t = R.save()
open(DST, 'w').write(norm_fields(t))
print('saved', DST)
