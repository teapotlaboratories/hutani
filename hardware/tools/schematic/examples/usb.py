"""T121: USB and Charger sheet redraw (from main's sheet; re-runnable). Netlist must stay identical."""
import sys, shutil; sys.path.insert(0, '.')
from redraw import Redraw
from sed import frame, text, norm_fields
import gfx
from f4lib import fd_wrap, hnotes, table
D = sys.argv[1] if len(sys.argv) > 1 else 'f4'
SRC = '../../hardware/kicad/usb_and_charger.kicad_sch'; DST = D + '/usb_and_charger.kicad_sch'
shutil.copy(SRC, DST)
R = Redraw(DST)
P = R.place; W = R.w; Fd = fd_wrap(R); G = lambda x, y, rot=0: R.pwr('GND', x, y, rot)

# ---------------- A. USB-C port + ESD (frame 14,14 - 122,96)
P('J1', 30.48, 55.88); Fd('J1', 'top', dy=-17)
W('J1.SH', 'J1.A1'); G(30.48, 78.74); R.pwr('PWR_FLAG', 26.67, 78.74, 180)
R.nc('J1', 'A8'); R.nc('J1', 'B8')
W('J1.A4', (48.26, 40.64), (48.26, 22.86), (93.98, 22.86))
P('TP1', 53.34, 22.86); P('C1', 81.28, 25.4); Fd('C1'); G(81.28, 27.94); R.pwr('PWR_FLAG', 88.9, 22.86); R.pwr('VBUS', 93.98, 22.86)
P('R1', 76.2, 45.72, rot=90); Fd('R1', 'above'); W('J1.A5', 'R1.1'); W('R1.2', (91.44, 45.72), (91.44, 48.26)); G(91.44, 48.26)
P('R2', 78.74, 48.26, rot=90); Fd('R2', 'below'); W('J1.B5', 'R2.1'); W('R2.2', (86.36, 48.26), (86.36, 50.8)); G(86.36, 50.8)
P('R23', 50.8, 40.64, rot=0); Fd('R23'); W('R23.2', (50.8, 45.72))
P('R24', 60.96, 40.64, rot=0); Fd('R24'); W('R24.2', (60.96, 48.26))
W('R23.1', 'R24.1', (104.14, 38.1)); R.label('hierarchical_label', 'USB_CC_SENSE', 104.14, 38.1, 0)
P('R25', 96.52, 40.64, rot=0); Fd('R25'); G(96.52, 43.18)
W('J1.A7', (48.26, 53.34), (48.26, 55.88), 'J1.B7'); W((48.26, 53.34), (53.34, 53.34)); R.label('label', 'USB_CONN_DN', 53.34, 53.34, 0)
W('J1.A6', (48.26, 58.42), (48.26, 60.96), 'J1.B6'); W((48.26, 58.42), (53.34, 58.42)); R.label('label', 'USB_CONN_DP', 53.34, 58.42, 0)
P('U1', 88.9, 76.2); Fd('U1', 'left', dx=-1.27, dy=7.62)
W((78.74, 76.2), 'U1.1'); R.label('label', 'USB_CONN_DN', 78.74, 76.2, 180, i=1)
W((78.74, 78.74), 'U1.3'); R.label('label', 'USB_CONN_DP', 78.74, 78.74, 180, i=1)
W('U1.5', (88.9, 66.04)); R.pwr('VBUS', 88.9, 66.04)
P('C22', 81.28, 68.58, rot=270); Fd('C22', 'top', dy=-0.5); W('C22.1', (88.9, 68.58)); G(78.74, 68.58)
G(88.9, 83.82)
W('U1.6', (109.22, 76.2)); R.label('hierarchical_label', 'USB_DN', 109.22, 76.2, 0)
W('U1.4', (109.22, 78.74)); R.label('hierarchical_label', 'USB_DP', 109.22, 78.74, 0)
P('R26', 101.6, 71.12, rot=180); Fd('R26', 'left'); W((101.6, 76.2), 'R26.1'); W('R26.2', (101.6, 66.04), (106.68, 66.04)); R.label('label', 'CHG_DN', 106.68, 66.04, 0)
P('R27', 104.14, 83.82, rot=0); Fd('R27', 'left'); W((104.14, 78.74), 'R27.1'); W('R27.2', (109.22, 86.36)); R.label('label', 'CHG_DP', 109.22, 86.36, 0)

# ---------------- B. DC input protection (frame 14,106 - 122,150)
yb = 115.57
P('J2', 22.86, yb); Fd('J2', 'top', dy=-1.27)
P('Q11', 40.64, yb + 2.54); Fd('Q11', 'top', dy=-4.5)
W('J2.1', 'Q11.3'); W('J2.2', (30.48, yb + 2.54)); G(30.48, yb + 2.54)
W('Q11.2', (114.3, yb))
P('D3', 53.34, yb + 2.54); Fd('D3'); W('D3.2', (53.34, yb + 7.62), 'Q11.1')
P('R22', 45.72, yb + 10.16, rot=0); Fd('R22'); G(45.72, yb + 12.7)
P('D1', 68.58, yb + 2.54); Fd('D1'); G(68.58, yb + 5.08)
P('R3', 81.28, yb + 2.54, rot=0); Fd('R3'); P('C2', 81.28, yb + 7.62); Fd('C2'); G(81.28, yb + 10.16)
P('C3', 96.52, yb + 2.54); Fd('C3'); G(96.52, yb + 5.08)
P('TP2', 104.14, yb); R.pwr('PWR_FLAG', 109.22, yb); R.pwr('VDCIN', 114.3, yb)

# ---------------- E. SYS / BAT capacitors (frame 14,154 - 122,194)
ys = 162.56
R.pwr('VSYS', 22.86, ys); W((22.86, ys), (111.76, ys))
for i, c in enumerate(('C14', 'C15', 'C16', 'C17', 'C18', 'C19')):
    P(c, 30.48 + 15.24 * i, ys + 2.54); Fd(c); G(30.48 + 15.24 * i, ys + 5.08)
P('TP3', 111.76, ys)
yv = 177.8
R.pwr('VBAT', 22.86, yv); W((22.86, yv), (55.88, yv))
P('C20', 30.48, yv + 2.54); Fd('C20'); G(30.48, yv + 5.08); P('C21', 45.72, yv + 2.54); Fd('C21'); G(45.72, yv + 5.08)
P('TP4', 55.88, yv)
P('TP5', 68.58, yv + 5.08); G(68.58, yv + 5.08)

# ---------------- D. input FETs + charger (frame 126,14 - 285,162)
X, Y = 215.9, 88.9
P('U2', X, Y); Fd('U2', 'top', dy=-29.85)
P('Q1', 147.32, 63.5, rot=90, mirror=None); P('Q2', 162.56, 63.5, rot=90, mirror='y'); Fd('Q1', 'top', dy=-4.5); Fd('Q2', 'top', dy=-4.5)
W('Q1.2', 'Q2.2'); P('D4', 154.94, 64.77, rot=90); Fd('D4', 'bottom', dy=3.5); W('D4.2', (154.94, 60.96)); W('D4.1', (154.94, 68.58))
W('Q1.1', 'Q2.1'); P('R20', 177.8, 68.58, rot=90); Fd('R20', 'below'); W('Q2.1', 'R20.1'); W('R20.2', 'U2.11')
W((137.16, 60.96), 'Q1.3'); R.pwr('VBUS', 137.16, 60.96)
W('Q2.3', 'U2.2')
P('Q3', 147.32, 43.18, rot=90, mirror=None); P('Q4', 162.56, 43.18, rot=90, mirror='y'); Fd('Q3', 'top', dy=-4.5); Fd('Q4', 'top', dy=-4.5)
W('Q3.2', 'Q4.2'); P('D5', 154.94, 44.45, rot=90); Fd('D5', 'bottom', dy=3.5); W('D5.2', (154.94, 40.64)); W('D5.1', (154.94, 48.26))
W('Q3.1', 'Q4.1'); P('R21', 134.62, 48.26, rot=270); Fd('R21', 'above'); W('Q3.1', 'R21.1'); W('R21.2', (129.54, 48.26), (129.54, 76.2), 'U2.10')
W((139.7, 40.64), 'Q3.3'); R.pwr('VDCIN', 139.7, 40.64)
W('Q4.3', (215.9, 40.64)); W((170.18, 40.64), (170.18, 60.96)); R.pwr('PWR_FLAG', 215.9, 40.64)
for i, c in enumerate(('C4', 'C5', 'C6')):
    P(c, 175.26 + 13.97 * i, 43.18); Fd(c); G(175.26 + 13.97 * i, 45.72)
W('U2.9', (200.66, 66.04)); R.pwr('VBUS', 200.66, 66.04, 90)
W('U2.8', (200.66, 73.66)); R.pwr('VDCIN', 200.66, 73.66, 90)
W('U2.7', (200.66, 81.28)); R.label('label', 'CHG_DN', 200.66, 81.28, 180, i=1)
W('U2.6', (200.66, 83.82)); R.label('label', 'CHG_DP', 200.66, 83.82, 180, i=1)
W('U2.14', (200.66, 88.9)); R.label('hierarchical_label', 'I2C_SCL', 200.66, 88.9, 180)
W('U2.15', (200.66, 91.44)); R.label('hierarchical_label', 'I2C_SDA', 200.66, 91.44, 180)
W('U2.21', (177.8, 96.52)); R.label('hierarchical_label', 'CHG_INT', 177.8, 96.52, 180)
P('R10', 182.88, 93.98, rot=180); Fd('R10', 'left', dy=-2.54); R.pwr('VCC_3V3', 182.88, 91.44)
P('R5', 200.66, 99.06, rot=270); Fd('R5', 'below'); W('U2.13', 'R5.1'); G(198.12, 99.06, 270)
P('SW1', 185.42, 104.14, rot=0); Fd('SW1', 'below'); W('U2.12', 'SW1.2'); G(180.34, 104.14, 270)
P('R6', 200.66, 111.76, rot=270); Fd('R6', 'below'); W('U2.20', 'R6.1'); G(198.12, 111.76, 270)
W('U2.5', (266.7, 96.52), (266.7, 135.89), (175.26, 135.89), (175.26, 109.22), 'U2.17')
W('U2.16', (203.2, 116.84), (203.2, 124.46))
P('R7', 195.58, 124.46, rot=90); Fd('R7', 'above'); W('R7.1', (175.26, 124.46)); W('R7.2', (203.2, 124.46))
P('R8', 203.2, 127.0, rot=0); Fd('R8'); G(203.2, 129.54)
W((200.66, 124.46), (200.66, 132.08), (190.5, 132.08)); R.label('hierarchical_label', 'TS', 190.5, 132.08, 180)
G(X, 121.92)
Xr = X + 8.89
W('U2.29', (Xr + 2.54, 60.96), (Xr + 2.54, 43.18), (Xr + 5.08 + 3 * 13.97, 43.18))
for i, c in enumerate(('C7', 'C8', 'C9', 'C10')):
    P(c, Xr + 5.08 + 13.97 * i, 45.72); Fd(c); G(Xr + 5.08 + 13.97 * i, 48.26)
P('C11', Xr + 5.08, 68.58, rot=0); Fd('C11', dy=-1.27); W('U2.4', 'C11.1'); W('U2.28', 'C11.2')
P('L1', Xr + 20.32, 76.2, rot=0); Fd('L1'); W('C11.2', (Xr + 20.32, 71.12), 'L1.1')
P('C12', Xr + 5.08, 83.82, rot=0); Fd('C12'); W('U2.26', 'C12.1'); W('U2.19', 'C12.2'); W('C12.1', (Xr + 20.32, 81.28), 'L1.2')
P('D2', Xr + 5.08, 91.44, rot=0); Fd('D2', 'below'); W('U2.1', 'D2.1'); P('R9', Xr + 12.7, 91.44, rot=90); Fd('R9', 'above'); W('D2.2', 'R9.1'); W('R9.2', (Xr + 17.78, 91.44), (Xr + 17.78, 96.52))
P('C13', Xr + 22.86, 99.06, rot=0); Fd('C13'); G(Xr + 22.86, 101.6)
W('U2.25', (Xr + 5.08, 101.6)); R.pwr('VSYS', Xr + 5.08, 101.6, 270)
W('U2.22', (Xr + 5.08, 106.68)); R.pwr('VBAT', Xr + 5.08, 106.68, 270)
W('U2.24', (Xr + 5.08, 111.76)); R.label('hierarchical_label', 'SDRV', Xr + 5.08, 111.76, 0)
P('R4', Xr + 7.62, 116.84, rot=90); Fd('R4', 'above'); W('U2.18', 'R4.1'); W('R4.2', (Xr + 12.7, 116.84)); R.pwr('VCELL', Xr + 12.7, 116.84, 270)

F = ''
F += frame(14, 14, 122, 102, 'USB-C Port + ESD')
F += hnotes(16.54, 99.46, [('Function', 'USB 2.0 gadget to the laptop, and charging (H-6)'),
                           ('Settings', 'Rd 5.1k on CC1/CC2; R23-R25 CC sense to'),
                           ('', 'SARADC_IN1 (H-15); IINDPM set from it (F-10)'),
                           ('Decision', 'R26/R27 0R not fitted: charger BC1.2 lines'),
                           ('', 'open, firmware sets AUTO_INDET_EN = 0 (T52)'),
                           ('Check on board 1', 'CC thresholds vs Type-C tables')])
F += frame(14, 106, 122, 150, 'DC Input')
F += hnotes(16.54, 147.46, [('Function', 'any DC source 3.6–24 V, solar panels included (P-12); firmware caps',),
                            ('', 'the input at 2.0 A (F-7). J2 KF2EDGR-3.81-2P, 8 A, pin 1 = + (H-13, T38)'),
                            ('Protection', 'TI_BQ25798.pdf Fig 10-1 p.130: Q11 WST2319 reverse'),
                            ('', 'P-FET, D3 12 V gate clamp; D1 SMAJ24A TVS; R3/C2 snubber'),
                            ('Check on board 1', 'Q11/Q3/Q4 temperature at 5 V in, 2.0 A (F-7)')])
F += frame(14, 154, 122, 194, 'SYS / BAT Caps')
F += hnotes(74.0, 185.46, [('Function', 'output decoupling'), ('Values', 'SYS 5 × 10 µF + 100 nF,'),
                           ('', 'BAT 2 × 10 µF'), ('Source', 'TI Rev C p.18 test setup')])
F += frame(126, 14, 285, 151, 'BQ25798 Buck-Boost Charger')
F += hnotes(128.54, 148.46, [('Function', 'buck-boost charger and power path; USB-C on VAC1, DC or solar on VAC2 (H-9)'),
                             ('Decision', 'BQ25798 over CN3791 + TP4056 for dual input, power path and'),
                             ('', 'telemetry (owner, 2026-11-20)'),
                             ('Settings', 'ILIM_HIZ to REGN: maximum input limit (TI p.5); TS: 0–60 °C (F-11)'),
                             ('Check on board 1', 'VAC_OVP POR 26 V; cold start on the panel alone (P-8)')])
# power path mini diagram (inside the charger frame, left of U2)
c1, c2 = (131.0, 147.0), (149.0, 165.0)
F += gfx.heading('Power path', 131.0, 81.0)
def B(c, y, l): return gfx.box(c[0], y, c[1], y + 6.35, l, size=1.0)
def mid(c): return (c[0] + c[1]) / 2
F += B(c1, 83.0, ['J1 USB-C', 'VBUS']) + B(c2, 83.0, ['J2 DC IN', 'Q11, D1 TVS'])
F += gfx.arrow(mid(c1), 89.35, mid(c1), 92.71, head=0.8) + gfx.arrow(mid(c2), 89.35, mid(c2), 92.71, head=0.8)
F += B(c1, 92.71, ['Q1/Q2', 'ACDRV1']) + B(c2, 92.71, ['Q3/Q4', 'ACDRV2'])
F += gfx.arrow(mid(c1), 99.06, mid(c1), 102.87, head=0.8) + gfx.arrow(mid(c2), 99.06, mid(c2), 102.87, head=0.8)
F += gfx.box(c1[0], 102.87, c2[1], 109.22, ['BQ25798 buck-boost', 'charger VBUS in'], size=1.0)
F += gfx.arrow(mid(c1), 109.22, mid(c1), 113.03, head=0.8) + gfx.arrow(mid(c2), 109.22, mid(c2), 113.03, head=0.8)
F += B(c1, 113.03, ['VSYS', 'hold-off, 5 V']) + B(c2, 113.03, ['VBAT', 'Q13 to cells'])
# firmware settings table
F += frame(126, 153, 175, 196, 'BQ25798 Settings')
tb, th = table(128.0, 154.5, [18.0, 27.0], [
    ('Firmware', 'Value (source)'), ('EN_MPPT', '1 at boot (F-1)'), ('VREG', '≤ 4.2 V (F-2)'),
    ('Watchdog', 'serviced or off (F-3)'), ('VAC_OVP', '26 V, POR (F-7)'), ('IINDPM', '≤ 2.0 A, any VIN (F-7)'),
    ('ICHG', '≤ 2.5 A (F-9)'), ('Ship mode', 'SDRV_CTRL = 10 (F-4)'), ('AUTO_INDET_EN', '0, R26/R27 open (F-10)'),
    ('TS, JEITA', 'on; suspend 45–60 °C (F-11)')])
F += tb
R.add(F)
t = R.save()
open(DST, 'w').write(norm_fields(t))
print('saved')
