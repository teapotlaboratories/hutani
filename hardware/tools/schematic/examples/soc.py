"""T121: SoC sheet redraw (from main's sheet; re-runnable). Usage: python3 soc.py [destdir=f1]. Netlist must stay identical."""
import sys, shutil; sys.path.insert(0, '.')
from redraw import Redraw
from sed import frame, norm_fields, text, move_multi, insert
import gfx
from t121fix import fnotes
CW = 1.12
from t121fix import gnd_values, shift_unit_fields
D = sys.argv[1] if len(sys.argv) > 1 else 'f1'
SRC = '../../hardware/kicad/soc.kicad_sch'; DST = D + '/soc.kicad_sch'
shutil.copy(SRC, DST)
R = Redraw(DST, pwr_base=10500)
P = R.place; W = R.w; Fd = R.fld; G = lambda x, y, rot=0: R.pwr('GND', x, y, rot)
H = lambda name, x, y, rot, i=0: R.label('hierarchical_label', name, x, y, rot, i=i)
def unit(u, x, y): P('U100', x, y, rot=0, mirror=None, unit=u); return lambda n: R.p('U100', n, u)

# ================= A. System: clocks, reset, I2C4, USB, ADC (frame 14,14 - 168,112)
p = unit(2, 88.9, 66.04)                     # left pin ends x 63.5, right 114.3
# 24 MHz: Y501 between XIN (node B) and the R501 side (node A), R502 1M across, C501/C502 loads
P('Y501', 43.18, 25.4, rot=0, mirror=None); Fd('Y501', 'left', dy=2.54); G(43.18, 27.94)
W('Y501.3', (55.88, 25.4)); W((50.8, 25.4), (50.8, p('68')[1]), p('68'))
P('C502', 55.88, 27.94, rot=0, mirror=None); Fd('C502'); G(55.88, 30.48)
W('Y501.1', (30.48, 25.4)); P('C501', 30.48, 27.94, rot=0, mirror=None); Fd('C501', 'left'); G(30.48, 30.48)
P('R502', 43.18, 17.78, rot=90, mirror=None); Fd('R502', 'above', dy=-0.8)
W((35.56, 25.4), (35.56, 17.78), 'R502.1'); W('R502.2', (50.8, 17.78), (50.8, 25.4))
P('R501', 55.88, 40.64, rot=90, mirror=None); Fd('R501', 'below', dy=0.8)
W(p('69'), 'R501.2'); W('R501.1', (17.78, 40.64), (17.78, 25.4), (30.48, 25.4))
# 32.768 kHz: Y502 vertical, C503 on XIN, C504 on XOUT
P('Y502', 40.64, 55.88, rot=270, mirror=None); Fd('Y502', 'right')
W(p('21'), (40.64, p('21')[1]), 'Y502.1'); W((40.64, p('21')[1]), (30.48, p('21')[1]))
P('C503', 30.48, 53.34, rot=0, mirror=None); Fd('C503', 'left'); G(30.48, 55.88)
W(p('20'), (55.88, p('20')[1]), (55.88, 60.96), (35.56, 60.96)); W('Y502.2', (40.64, 60.96))
P('C504', 35.56, 63.5, rot=0, mirror=None); Fd('C504', 'left'); G(35.56, 66.04)
# nPOR: R503 1k to VCC_3V3, C505 10 nF to GND
W(p('66'), (40.64, p('66')[1]))
P('R503', 60.96, 68.58, rot=0, mirror=None); Fd('R503', 'left', dy=-1.9); R.pwr('VCC_3V3', 60.96, 66.04)
P('C505', 40.64, 73.66, rot=0, mirror=None); Fd('C505', 'left'); G(40.64, 76.2)
W(p('57'), (58.42, p('57')[1]), (58.42, 83.82)); G(58.42, 83.82)
# right side
W(p('5'), (116.84, p('5')[1]), (116.84, 27.94), (142.24, 27.94)); H('I2C_SCL', 142.24, 27.94, 0)
P('R504', 127.0, 25.4, rot=0, mirror=None); Fd('R504', 'right', dy=-2.54); R.pwr('VCC_1V8', 127.0, 22.86)
W(p('7'), (142.24, p('7')[1])); H('I2C_SDA', 142.24, p('7')[1], 0)
P('R505', 132.08, 38.1, rot=180, mirror=None); Fd('R505', 'right', dy=-1.27); R.pwr('VCC_1V8', 132.08, 35.56)
for n, name in (('60', 'CHG_INT'), ('58', 'HALOW_BUSY'), ('63', 'C5_PWR_EN')):
    W(p(n), (119.38, p(n)[1])); H(name, 119.38, p(n)[1], 0)
R.ncs.append(p('59')); R.ncs.append(p('62'))
y = p('25')[1]; W(p('25'), (160.02, y))
P('R506', 144.78, y - 2.54, rot=180, mirror=None); Fd('R506', 'left', dy=-1.27); R.pwr('VBUS', 144.78, y - 5.08)
P('C506', 152.4, y + 2.54, rot=0, mirror=None); Fd('C506', 'left'); G(152.4, y + 5.08)
P('R507', 160.02, y + 2.54, rot=0, mirror=None); Fd('R507', 'right'); G(160.02, y + 5.08)
for n, rr, loc, hier in (('27', 'R508', 'USB_SOC_DP', 'USB_DP'), ('26', 'R509', 'USB_SOC_DN', 'USB_DN')):
    y = p(n)[1]; P(rr, 132.08, y, rot=90, mirror=None); Fd(rr, 'above' if n == '27' else 'below', dx=3.0, dy=-0.8 if n == '27' else 0.8)
    W(p(n), rr + '.1'); R.label('label', loc, 115.57, y, 0); W(rr + '.2', (137.16, y)); H(hier, 137.16, y, 0)
y = p('23')[1]
P('TP501', 121.92, y, rot=180, mirror=None); Fd('TP501', 'bottom', dy=3.81)
P('C507', 129.54, y + 2.54, rot=0, mirror=None); Fd('C507'); G(129.54, y + 5.08)
P('R510', 147.32, y, rot=90, mirror=None); Fd('R510', 'above', dy=-0.8); W(p('23'), 'R510.1'); W('R510.2', (157.48, y)); R.pwr('VCC_1V8', 157.48, y)
W(p('22'), (116.84, p('22')[1]), (116.84, 99.06), (142.24, 99.06)); H('USB_CC_SENSE', 142.24, 99.06, 0)
P('C508', 129.54, 101.6, rot=0, mirror=None); Fd('C508'); G(129.54, 104.14)

# ================= B. SDMMC0 + SPI1 (frame 172,14 - 285,74)
p = unit(3, 227.33, 44.45)                   # left pin ends 196.85, right 257.81
for n, name in (('11', 'SD_DET'), ('16', 'SD_CMD'), ('14', 'SD_D0'), ('12', 'SD_D1'), ('18', 'SD_D2'), ('17', 'SD_D3')):
    W(p(n), (184.15, p(n)[1])); H(name, 184.15, p(n)[1], 180)
y = p('15')[1]; P('R511', 190.5, y, rot=90, mirror=None); Fd('R511', 'above', dy=-0.8); W(p('15'), 'R511.2'); W('R511.1', (184.15, y)); H('SD_CLK', 184.15, y, 180)
y = p('38')[1]; P('R512', 264.16, y, rot=90, mirror=None); Fd('R512', 'above', dy=-0.8); W(p('38'), 'R512.1'); W('R512.2', (270.51, y)); H('C5_SPI_CLK', 270.51, y, 0)
for n, name in (('46', 'C5_SPI_MISO'), ('45', 'C5_SPI_MOSI'), ('40', 'C5_SPI_CS')):
    W(p(n), (270.51, p(n)[1])); H(name, 270.51, p(n)[1], 0)
for n in ('44', '42', '41', '39', '47', '48'): R.ncs.append(p(n))

# ================= C. SDIO to HaLow (frame 172,78 - 285,162)
p = unit(4, 233.68, 83.82)                  # left pin ends 203.2, right 264.16
y = p('111')[1]; P('R513', 196.85, y, rot=90, mirror=None); Fd('R513', 'above', dx=-1.5, dy=-0.8); W(p('111'), 'R513.2'); W('R513.1', (193.04, y)); H('HALOW_SDIO_CLK', 193.04, y, 180)
for n, name in (('112', 'HALOW_SDIO_CMD'), ('110', 'HALOW_SDIO_D0'), ('109', 'HALOW_SDIO_D1'), ('114', 'HALOW_SDIO_D2'), ('113', 'HALOW_SDIO_D3')):
    W(p(n), (193.04, p(n)[1])); H(name, 193.04, p(n)[1], 180)
for n, name in (('107', 'HALOW_RESET_N'), ('106', 'HALOW_WAKE'), ('104', 'HALOW_PWR_EN')):
    W(p(n), (266.7, p(n)[1])); H(name, 266.7, p(n)[1], 0)
R.ncs.append(p('105'))

# ================= D. GPIO1 bank (frame 14,116 - 168,196)
p = unit(5, 88.9, 158.75)                    # left pin ends 58.42, right 119.38
for n, name in (('72', 'I2C2_SCL'), ('73', 'I2C2_SDA'), ('74', 'C5_EN'), ('75', 'I2C0_SCL'), ('76', 'I2C0_SDA'), ('77', 'C5_BOOT'), ('78', 'EXP_GPIO1_B1')):
    W(p(n), (45.72, p(n)[1])); H(name, 45.72, p(n)[1], 180)
P('J501', 43.18, p('80')[1] + 2.54, rot=0, mirror=False); Fd('J501', 'left', dx=-1.27)
j1, j2, j3 = R.p('J501', '1'), R.p('J501', '2'), R.p('J501', '3')
W('J501.1', (53.34, j1[1]), (53.34, p('79')[1]), p('79')); W('J501.2', (55.88, j2[1]), (55.88, p('80')[1]), p('80'))
W('J501.3', (50.8, j3[1]), (50.8, j3[1] + 2.54)); G(50.8, j3[1] + 2.54)
for n, name in (('95', 'SPI0_CS0'), ('94', 'SPI0_CLK'), ('93', 'SPI0_MOSI'), ('92', 'SPI0_MISO'), ('91', 'GPS_PPS'), ('90', 'C5_HANDSHAKE'), ('84', 'EXP_GPIO1_C7'),
                ('89', 'GPS_RXD'), ('87', 'GPS_TXD'), ('86', 'C5_UART_TX'), ('85', 'C5_UART_RX')):
    W(p(n), (132.08, p(n)[1])); H(name, 132.08, p(n)[1], 0)
R.ncs.append(p('83'))

exec(open('soc_notes.py').read())
t = R.save()
T = shift_unit_fields(gnd_values(norm_fields(t)), 'U100', 2, 5.08, 0)
T, un, st = move_multi(T, [('A', (12, 12, 170, 126), 0, 2.54)])
T = insert(T, FRAMES)
open(DST, 'w').write(T)
print('saved')
