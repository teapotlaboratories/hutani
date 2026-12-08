"""T121: SoC Power sheet redraw (from main's sheet; re-runnable). Usage: python3 soc_power.py [destdir=f1]. Netlist must stay identical."""
import sys, shutil; sys.path.insert(0, '.')
from redraw import Redraw
from sed import frame, norm_fields, text
from t121fix import gnd_values, fnotes
import gfx
D = sys.argv[1] if len(sys.argv) > 1 else 'f1'
SRC = '../../hardware/kicad/soc_power.kicad_sch'; DST = D + '/soc_power.kicad_sch'
shutil.copy(SRC, DST)
R = Redraw(DST, pwr_base=15500)
P = R.place; W = R.w; Fd = R.fld; G = lambda x, y, rot=0: R.pwr('GND', x, y, rot)
H = lambda name, x, y, rot, i=0: R.label('hierarchical_label', name, x, y, rot, i=i)
C = lambda a, b: ['C%d' % n for n in range(a, b + 1)]
CW = 1.12

# ---------------- A. decoupling rows (frame 14,14 - 285,72)
def row(net, x0, y, caps, pitch=11.43):
    R.pwr(net, x0, y); xe = x0 + 7.62 + pitch * (len(caps) - 1); W((x0, y), (xe, y))
    for i, c in enumerate(caps):
        x = x0 + 7.62 + pitch * i; P(c, x, y + 2.54, rot=0, mirror=None); Fd(c); G(x, y + 5.08)
row('VDD_ARM', 22.86, 25.4, C(605, 607))
row('VDD_0V9', 64.77, 25.4, C(608, 620))
row('VCC_DDR', 22.86, 44.45, C(621, 624))
row('VCC_1V8', 76.2, 44.45, C(625, 628))
row('VCC_3V3', 129.54, 44.45, C(629, 636))

# ---------------- B. supply pins, unit 1 (frame 14,76 - 150,197)
U = 1; X, Y = 63.5, 121.92
P('U100', X, Y, rot=0, mirror=None, unit=U)
p = lambda n: R.p('U100', n, U)
W(p('115'), (30.48, p('115')[1])); R.pwr('VDD_ARM', 30.48, p('115')[1], 90)
dv = ['10', '51', '54', '55', '82', '103', '116', '71', '67']
for n in dv: W(p(n), (35.56, p(n)[1]))
W((35.56, p(dv[0])[1]), (35.56, p(dv[-1])[1])); W((35.56, p('55')[1]), (30.48, p('55')[1])); R.pwr('VDD_0V9', 30.48, p('55')[1], 90)
dq = ['49', '50', '56']
for n in dq: W(p(n), (35.56, p(n)[1]))
W((35.56, p('49')[1]), (35.56, p('56')[1])); W((35.56, p('50')[1]), (30.48, p('50')[1])); R.pwr('VCC_DDR', 30.48, p('50')[1], 90)
a18 = ['70', '31', '53']
for n in a18: W(p(n), (91.44, p(n)[1]))
W((91.44, p('70')[1]), (91.44, p('53')[1])); W((91.44, p('70')[1]), (101.6, p('70')[1])); R.pwr('VCC_1V8', 101.6, p('70')[1], 270)
# filtered analogue supplies: pin -> node (flag, cap) -> filter -> rail
y0 = p('96')[1]
for (pin, cap, flt, net), ry in zip((('96', 'C601', 'FB601', 'VCC_1V8'), ('24', 'C602', 'R601', 'VCC_1V8'), ('1', 'C603', 'R602', 'VCC_1V8'), ('19', 'C604', 'R603', 'VCC_3V3')),
                                   (y0, y0 + 12.7, y0 + 25.4, y0 + 38.1)):
    y = p(pin)[1]
    R.pwr('PWR_FLAG', 96.52, ry)
    P(cap, 101.6, ry + 2.54, rot=0, mirror=None); Fd(cap, 'right'); G(101.6, ry + 5.08)
    P(flt, 116.84, ry, rot=90, mirror=None); Fd(flt, 'top', dy=-1.6) if flt == 'FB601' else Fd(flt, 'above', dy=-0.8)
    W(p(pin), (93.98, y), (93.98, ry), flt + '.1'); W(flt + '.2', (127.0, ry)); R.pwr(net, 127.0, ry, 270)
v33 = ['61', '28', '101', '81', '43', '13', '108', '88']
for n in v33: W(p(n), (91.44, p(n)[1]))
W((91.44, p('61')[1]), (91.44, p('88')[1])); W((91.44, p('88')[1]), (101.6, p('88')[1])); R.pwr('VCC_3V3', 101.6, p('88')[1], 270)
G(*p('129')); G(*p('37'))
x52, y52 = p('52'); P('R604', x52, y52 + 2.54, rot=0, mirror=None); Fd('R604'); G(x52, y52 + 5.08)

# ---------------- C. unit 6: Ethernet PHY, codec, spare GPIO (frame 154,76 - 285,162)
U = 6; X, Y = 218.44, 109.22
P('U100', X, Y, rot=0, mirror=None, unit=U)
for n in ('117', '118', '119', '120', '121', '122', '123', '124', '125', '126', '127', '128', '3', '65', '6', '8', '9'): R.ncs.append(p(n))
for n, name in (('2', 'HALOW_FEM_EN'), ('4', 'GPS_PWR_EN'), ('64', 'C5_DATA_READY')):
    W(p(n), (177.8, p(n)[1])); H(name, 177.8, p(n)[1], 180)
for n, name in (('98', 'ETH_RXP'), ('97', 'ETH_RXN'), ('100', 'ETH_TXP'), ('99', 'ETH_TXN'), ('34', 'MIC0P'), ('33', 'MIC0N'), ('36', 'MIC1P'), ('35', 'MIC1N'), ('29', 'LINEOUT'), ('32', 'MICBIAS')):
    W(p(n), (256.54, p(n)[1])); H(name, 256.54, p(n)[1], 0)
for n, part in (('102', 'R605'), ('30', 'C637')):
    x, y = p(n); W((x, y), (271.78, y)); P(part, 271.78, y + 2.54, rot=0, mirror=None); Fd(part); G(271.78, y + 5.08)

F = ''
# ---- A
F += frame(14, 14, 285, 72, 'RV1106 Decoupling')
n, h = fnotes(16.5, 57, [('Function', ['Decoupling for every U100 supply-pin group, all on the bottom side under U100 at its pins (bottom assembly, board decision 2026-11-20).']),
                         ('Decision', ['One TLV62569 per rail (owner 2026-11-20): the EA3036C of the Core1106 is rated 1 A per channel, while Rockchip gives peaks of 1.6 A on VDD_0V9 plus 0.5 A on VDD_ARM (reference p.5).'])], int(205 / CW))
F += n
t, th = gfx.grid_table(229, 17, [15, 9, 22, 8], [['Rail', 'Pins', 'Caps here', 'Step'], ['VDD_ARM', '1', '10u 1u 100n', '1'], ['VDD_0V9', '9', '2x10u 2x1u 9x100n', '1'],
                                                ['VCC_DDR', '3', '2x10u 1u 100n', '2'], ['VCC_1V8', '3', '2x1u 2x100n', '2'], ['VCC_3V3', '8', '8x100n', '3']], row_h=3.4, size=1.0, vc=True)
F += t
# power-up order sketch
lx, x0, x1 = 229, 245, 283
for i, (lab, tr) in enumerate((('VDD_0V9/ARM', 250), ('VCC_1V8/DDR', 262), ('VCC_3V3', 274))):
    yb = 43 + i * 4.8
    F += gfx.poly([(x0, yb), (tr, yb), (tr + 1.5, yb - 3), (x1, yb - 3)], 0.25)
    F += text(lab, lx, yb, size=1.0, just='left bottom')
F += gfx.arrow(250, 56.5, 262, 56.5, 0.15, head=0.8, both=True) + gfx.arrow(262, 56.5, 274, 56.5, 0.15, head=0.8, both=True)
F += text('> 1 ms', 256, 55.3, size=1.0, just='') + text('> 1 ms', 268, 55.3, size=1.0, just='')
F += text('Power-up order (HDG V1.1 2.2.1), not to scale', 229, 61, size=1.0, italic=True, just='left bottom')
# ---- B
F += frame(14, 76, 150, 197, 'RV1106 Supply Pins')
n1, h1 = fnotes(16.5, 181.5, [('Settings', ['VDD_ARM tied to VDD_0V9 by R19 0R; VDD_0V9 set to 0.906 V by R51 51k / R52 100k (Power sheet).',
                                          'Analogue pins: FB601 120R@100MHz to pin 96, R601/R602 1R to pins 24 and 1 (VCCIO7 = 1.8 V), R603 100R to pin 19 (RTC), each with its own cap. DRAM_ZQ: R604 240R 1%.'])], int(64 / CW))
n2, h2 = fnotes(84, 181.5, [('Decision', ['R51 51k (was 47k) keeps VDD_ARM above CPU_DVDD 0.85 V min after the R19 drop (T117, datasheet V2.2 Table 3-2).'])], int(62 / CW))
F += n1 + n2
# ---- C
F += frame(154, 76, 285, 162, 'Ethernet, Codec, GPIO')
n, h = fnotes(156.5, 141, [('Function', ['FEPHY and codec pins go to the expansion FPCs (H-17): FEPHY_EXTR R605 6.04k 1%, CODEC_VCM C637 4.7 uF.']),
                           ('Decision', ['HALOW_FEM_EN on pin 2 (T118): pin 117 is input only. Pins 117-128 (GPI3_B0-C3) are inputs only: never use them as outputs (datasheet V2.2 p.24). C5_DATA_READY on GPIO0_A5 wakes the SoC from suspend (T105).'])], int(70 / CW))
F += n
R.add(F)
t = R.save()
T = gnd_values(norm_fields(t))
open(DST, 'w').write(T)
print('saved')
