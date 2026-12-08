"""T121: microSD sheet redraw (from main's sheet; re-runnable). Usage: python3 microsd.py [destdir=f1]. Netlist must stay identical."""
import sys, shutil; sys.path.insert(0, '.')
from redraw import Redraw
from sed import frame, norm_fields
from t121fix import gnd_values
D = sys.argv[1] if len(sys.argv) > 1 else 'f1'
SRC = '../../hardware/kicad/microsd.kicad_sch'; DST = D + '/microsd.kicad_sch'
shutil.copy(SRC, DST)
R = Redraw(DST, pwr_base=16000)
P = R.place; W = R.w; Fd = R.fld; G = lambda x, y, rot=0: R.pwr('GND', x, y, rot)
H = lambda name, x, y, rot, i=0: R.label('hierarchical_label', name, x, y, rot, i=i)

# socket and VDD
P('J401', 139.7, 71.12, rot=0, mirror=None); Fd('J401', 'right', dx=8.9, dy=-2.54)
G(137.16, 86.36); G(142.24, 86.36)
R.pwr('VCC_3V3', 45.72, 33.02); W((45.72, 33.02), (139.7, 33.02), 'J401.4')
for x, c in ((96.52, 'C401'), (109.22, 'C402'), (121.92, 'C404')):
    P(c, x, 35.56, rot=0, mirror=None); Fd(c); G(x, 38.1)
# bus: hierarchical labels straight to the socket
for name, pin in (('SD_CLK', '5'), ('SD_CMD', '3'), ('SD_D0', '7'), ('SD_D1', '8'), ('SD_D2', '1'), ('SD_D3', '2')):
    x, y = R.p('J401', pin); W((45.72, y), (x, y)); H(name, 45.72, y, 180)
# card detect
H('SD_DET', 45.72, 81.28, 180)
P('R402', 76.2, 81.28, rot=90, mirror=None); Fd('R402', 'above', dy=-0.8)
W((45.72, 81.28), 'R402.1'); W('R402.2', 'J401.9')
P('R403', 60.96, 86.36, rot=0, mirror=None); Fd('R403'); W((60.96, 81.28), 'R403.1'); G(60.96, 88.9)
# ESD: U401 on DET, SD_D1, SD_D0; U402 on CLK, CMD, D3, D2. NC pins tied to their channel (straight-through)
P('U401', 99.06, 106.68, rot=0, mirror=None); Fd('U401', 'top', dy=-9.5)
W((86.36, 81.28), 'U401.10', 'U401.1')
W('U401.7', 'U401.4', (116.84, 104.14)); H('SD_D1', 116.84, 104.14, 0, i=1)
W('U401.6', 'U401.5', (116.84, 109.22)); H('SD_D0', 116.84, 109.22, 0, i=1)
R.nc('U401', '2'); R.nc('U401', '9'); G(99.06, 119.38)
P('U402', 154.94, 106.68, rot=0, mirror=None); Fd('U402', 'top', dy=-9.5)
W('U402.10', 'U402.1', (137.16, 104.14)); H('SD_CLK', 137.16, 104.14, 180, i=1)
W('U402.9', 'U402.2', (137.16, 109.22)); H('SD_CMD', 137.16, 109.22, 180, i=1)
W('U402.7', 'U402.4', (172.72, 104.14)); H('SD_D3', 172.72, 104.14, 0, i=1)
W('U402.6', 'U402.5', (172.72, 109.22)); H('SD_D2', 172.72, 109.22, 0, i=1)
G(154.94, 119.38)

import gfx
from t121fix import fnotes
CW = 1.12   # mm per character at 1.27 mm text
F = ''
# ---------- A. circuit
F += frame(14, 14, 196, 150, 'microSD Card + ESD')
n, h = fnotes(16.5, 130, [
    ('Function', ['J401 push-push microSD socket (ShouHan TF PUSH) on SDMMC0: the boot card. Bus labels come from the SoC sheet.']),
    ('Settings', ['SD 2.0, 4-bit at 3.3 V: VCCIO4 is fixed at 3.3 V, so no 1.8 V UHS switching (HDG p.23, H-14). VDD: C401 4.7 uF + C402/C404 100 nF. Card detect: R402 100R to SD_DET, low = card present.']),
    ('Check on board 1', ['The Cd contact is assumed to close to the shell (datasheet silent). If it does not, fit R403 10k (DNP fallback).'])], int(118 / CW))
F += n
# ---------- B. bus path diagram
F += frame(200, 14, 285, 150, 'SD Bus Path')
bx0, bx1 = 206, 279
blocks = [(['RV1106 SDMMC0', 'VCCIO4 3.3 V, pins 11-18'], 20), (['R511 22R', 'series on SD_CLK (HDG Table 2-7)'], 37),
          (['Bottom-layer bus', 'over the In2 GND zone SD_GND_REF (T56)', 'GND via within 1 mm of each escape (T58)'], 54),
          (['U401 / U402 ESD', 'TPD4E05U06, 0.5 pF max (H-16)'], 74), (['J401 microSD socket', 'card detect to SD_DET'], 91)]
hts = [10, 10, 13, 10, 10]
for (L, y0), hh in zip(blocks, hts):
    F += gfx.box(bx0, y0, bx1, y0 + hh, L)
for (L, y0), hh, (L2, y1) in zip(blocks, hts, blocks[1:]):
    F += gfx.arrow((bx0 + bx1) / 2, y0 + hh, (bx0 + bx1) / 2, y1)
n, h = fnotes(202.5, 108, [
    ('Decision', ['Bus on the bottom layer: the top has no room (owner 2026-11-23). The In2 GND zone under it keeps a GND reference all the way (T56, 2026-11-24).',
                  'ESD at the socket (owner 2026-11-23, H-16): HDG 3.3.1 asks for < 1 pF close to the connector.',
                  'Length matching best effort: 12 mm spread per bus (H-14).'])], int(78 / CW))
F += n
# ---------- C. boot
F += frame(14, 154, 172, 197, 'Boot from microSD')
n, h = fnotes(16.5, 159, [
    ('Decision', ['Boot from the microSD card only: no SPI flash, no eMMC (owner 2026-11-20, H-10).',
                  'Card VDD straight from VCC_3V3, no power switch (T71, owner 2026-11-26): the boot card must be powered from reset. A hung card is reset by power-cycling the node (BQ25798 System Power Reset, TI p.73).',
                  'SD_DET low switches the SDMMC pins from JTAG/UART to SD (HDG 2.1.4).'])], int(88 / CW))
F += n
by = 162
for i, (L, dash) in enumerate(((['SPI flash', 'not fitted'], True), (['eMMC', 'not fitted'], True), (['microSD', 'boots'], False))):
    x0 = 112 + i * 20
    F += gfx.box(x0, by, x0 + 16, by + 9, L, dash=dash)
    if i: F += gfx.arrow(x0 - 4, by + 4.5, x0, by + 4.5)
F += gfx.text('BootRom order (HDG 2.1.3)', 112, by + 13.5, size=1.0, italic=True) if hasattr(gfx, 'text') else ''
R.add(F)
t = R.save()
T = gnd_values(norm_fields(t))
open(DST, 'w').write(T)
print('saved')
