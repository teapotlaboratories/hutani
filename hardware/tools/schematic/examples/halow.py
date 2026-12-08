"""T121: HaLow sheet redraw (from main's sheet; re-runnable; argv[1] = destination project dir, default f3)."""
import sys; sys.path.insert(0, '.')
from f3lib import start, finish, frame, nblock, link
R = start('halow.kicad_sch', 6)
P = R.place; W = R.w; Fd = R.fld; G = lambda x, y, rot=0: R.pwr('GND', x, y, rot)
HL = 'hierarchical_label'

# ---------------- supply decoupling (frame 14,14 - 285,46)
yr = 27.94
R.pwr('VCC3V3_HALOW', 152.4, yr); W((152.4, yr), (198.12, yr))
for i, c in enumerate(('C704', 'C703', 'C702', 'C701')):
    x = 160.02 + 12.7 * i; P(c, x, yr + 2.54, rot=0); Fd(c); G(x, yr + 5.08)
R.pwr('VDD_FEM', 218.44, yr); W((218.44, yr), (238.76, yr))
for i, c in enumerate(('C706', 'C705')):
    x = 226.06 + 12.7 * i; P(c, x, yr + 2.54, rot=0); Fd(c); G(x, yr + 5.08)

# ---------------- module (frame 14,50 - 285,164)
UX, UY = 152.4, 109.22
P('U701', UX, UY); Fd('U701', 'bottom', dy=45.72)
# supplies at the top pins
W('U701.25', (147.32, 68.58), (152.4, 68.58), 'U701.19'); W((149.86, 68.58), (149.86, 66.04)); R.pwr('VCC3V3_HALOW', 149.86, 66.04)
W('U701.32', (157.48, 68.58), (165.1, 68.58), (165.1, 66.04)); R.pwr('VDD_FEM', 165.1, 66.04)
G(UX, 147.32)
# SDIO with pull-ups
xl, xr = 96.52, 119.38
for num, name, ref in (('18', 'CLK', 'R701'), ('21', 'CMD', 'R702'), ('17', 'D0', 'R703'), ('16', 'D1', 'R704'), ('23', 'D2', 'R705'), ('22', 'D3', 'R706')):
    L = R.p('U701', num)[1]
    W((xl, L), 'U701.' + num); R.label(HL, 'HALOW_SDIO_' + name, xl, L, 180)
    P(ref, xr, L - 2.54, rot=0); Fd(ref, 'right', dy=-1.27); R.pwr('VCC3V3_HALOW', xr, L - 5.08, 90)
for num, name in (('35', 'HALOW_RESET_N'), ('36', 'HALOW_WAKE'), ('34', 'HALOW_BUSY')):
    L = R.p('U701', num)[1]; W((xl, L), 'U701.' + num); R.label(HL, name, xl, L, 180)
P('R707', xr, R.p('U701', '34')[1] + 2.54, rot=0); Fd('R707'); G(xr, R.p('U701', '34')[1] + 5.08)
# antenna
ya = R.p('U701', '38')[1]; W('U701.38', (185.42, ya)); R.label(HL, 'HALOW_ANT', 185.42, ya, 0)
# JTAG + unused GPIO pull-downs
xp = 195.58; xg = 205.74
for rn, pin1 in (('RN701', '4'), ('RN702', '9'), ('RN703', '28'), ('RN704', '14')):
    y1 = R.p('U701', pin1)[1]
    if rn == 'RN702': y1 = R.p('U701', '9')[1]
    P(rn, xp, y1 + 5.08, rot=270, mirror=None); Fd(rn, 'right', dx=12.7)
for a, b in (('4', 'RN701.1'), ('5', 'RN701.2'), ('7', 'RN701.3'), ('8', 'RN701.4'), ('33', 'RN702.2'), ('30', 'RN702.3'), ('29', 'RN702.4'),
             ('28', 'RN703.1'), ('27', 'RN703.2'), ('24', 'RN703.3'), ('14', 'RN704.1'), ('13', 'RN704.2')):
    W('U701.' + a, b)
y7 = R.p('U701', '15')[1]; W('U701.15', (180.34, y7), (180.34, R.p('RN704', '3')[1]), 'RN704.3')
P('R708', 177.8, R.p('U701', '9')[1], rot=90); Fd('R708', 'above', dy=-0.635); W('U701.9', 'R708.1'); G(180.34, R.p('U701', '9')[1], 90)
gnd = [R.p(rn, n) for rn in ('RN701', 'RN702', 'RN703', 'RN704') for n in ('5', '6', '7', '8') if not (rn == 'RN704' and n == '5')]
for p in gnd: W(p, (xg, p[1]))
ytop = min(p[1] for p in gnd); ybot = max(p[1] for p in gnd)
W((xg, ytop), (xg, ybot + 5.08)); G(xg, ybot + 5.08)

F = frame(14, 14, 285, 46, 'Supply Decoupling')
F += nblock(17, 19, [
    ('Function', ['VBAT + VDD_IO 3.3 V (3.0-3.6 V), VDD_FEM 5 V (3.0-5.25 V): HT-HC01 V2 Table 3.2.3 p.12.']),
    ('Settings', ['100 nF + 10 uF per supply as in the Heltec SDIO reference; VDD_IO must not exceed VBAT (sec. 4.3.3 p.18).']),
    ('Decision', ['VCC3V3_HALOW has its own TLV62569 (HALOW_PWR_EN, off at boot); VDD_FEM 5 V through Q7 (HALOW_FEM_EN). Both on Radio Power.']),
    ('Check on board 1', ['Heltec typ.: 27 dBm 1 MHz TX VBAT 45 + VDD_FEM 390 mA, listen 26 mA (Tables 3.2.4.1/2 p.12-13); measure both.'])], n=112, pitch=1.9)[0]
F += frame(14, 50, 285, 164, 'HT-HC01 V2 HaLow Module')
d, yb = link(222.25, 281.94, 58.42, ['RV1106', 'SDIO M0'], ['HT-HC01', 'MM6108'], [
    ('CLK (22R R513)', '>'), ('CMD', '<>'), ('D0-D3', '<>'), ('RESET_N', '>'), ('WAKE', '>'), ('BUSY (wake)', '<')], bw=15.24, pitch=5.08)
F += d
F += nblock(222.25, yb + 4.5, [('SoC link', ['SDIO 2.0 up to 50 MHz (HT-HC01 V2 p.17). BUSY on GPIO0_A0 (pin 58) wakes the SoC from suspend (T105). '
                                              'Bus on the bottom layer over the In2 GND zone SDIO_GND_REF (T59).'])], n=50, pitch=1.9)[0]
ynote = R.p('U701', '34')[1] + 13.97
F += nblock(17, ynote, [('Function', ['SDIO: all bus pins pulled up, 10k (10k-100k, HT-HC01 V2 p.9 and sec. 4.3.1 p.17). '
                                      'RESET_N and WAKE are host outputs; BUSY is a host input (power save), R707 10k pull-down. '
                                      'JTAG and unused GPIO: 10k to GND (p.9 notes). ANT goes to the RF filter on the Antenna sheet.'])], n=100, pitch=1.9)[0]
F += frame(14, 168, 174, 197, 'HaLow Firmware and Decisions')
F += nblock(17, 172.5, [('Settings', ['802.11s mesh with mesh_fwding=0: batman-adv picks the path (N-1, N-4). Morse Micro Linux driver.',
                                      'Board config bcf_mf08551.bin only (R-2: Heltec warns other files can cause abnormal RF output).'])], n=60, pitch=1.9)[0]
F += nblock(96, 172.5, [('Decision', ['HT-HC01 V2 (MM6108) on the only SDIO controller (H-2, H-11, owner 2026-11-20).',
                                      'Band 902-928 MHz, 27 dBm, 1/2/4/8 MHz channels (H-4); region to confirm (R-1).'])], n=60, pitch=1.9)[0]
finish(R, F)
