"""T121: root sheet tidy (from main's root; re-runnable). usage: python3 root.py [destdir=f4]
Sheet boxes rearranged as a block diagram (power and storage left, SoC middle, radios right, as the board floorplan);
sheet pins re-placed along the box edges (cosmetic: the connection is by pin name), wires redrawn orthogonal."""
import sys, shutil, re; sys.path.insert(0, '.')
from sed import items, close, fmt, strip, insert, wire, rect, text, frame
import gfx
from f4lib import hnotes
D = sys.argv[1] if len(sys.argv) > 1 else 'f4'
SRC = '../../hardware/kicad/linknode.kicad_sch'; DST = D + '/linknode.kicad_sch'
shutil.copy(SRC, DST)
s = open(DST).read()

def col(y0, names, step=2.54): return {n: y0 + step * i for i, n in enumerate(names)}
USB = ['USB_DP', 'USB_DN', 'I2C_SCL', 'I2C_SDA', 'CHG_INT', 'USB_CC_SENSE']
SD = ['SD_CLK', 'SD_CMD', 'SD_D0', 'SD_D1', 'SD_D2', 'SD_D3', 'SD_DET']
EXP = ['I2C2_SDA', 'I2C2_SCL', 'I2C0_SDA', 'I2C0_SCL', 'SPI0_CS0', 'SPI0_CLK', 'SPI0_MOSI', 'SPI0_MISO', 'EXP_GPIO1_B1', 'EXP_GPIO1_C7']
ETH = ['ETH_TXP', 'ETH_TXN', 'ETH_RXP', 'ETH_RXN', 'MIC0P', 'MIC0N', 'MIC1P', 'MIC1N', 'MICBIAS', 'LINEOUT']
HAL = ['HALOW_SDIO_CLK', 'HALOW_SDIO_CMD', 'HALOW_SDIO_D0', 'HALOW_SDIO_D1', 'HALOW_SDIO_D2', 'HALOW_SDIO_D3', 'HALOW_RESET_N', 'HALOW_WAKE', 'HALOW_BUSY']
C5A = ['C5_SPI_CLK', 'C5_SPI_MISO', 'C5_SPI_MOSI', 'C5_SPI_CS', 'C5_HANDSHAKE']
C5B = ['C5_UART_TX', 'C5_UART_RX', 'C5_EN', 'C5_BOOT']
GPS = ['GPS_TXD', 'GPS_RXD', 'GPS_PPS']
yUSB = col(27.94, USB); ySD = col(83.82, SD); yEXP = col(116.84, EXP); yETH = col(157.48, ETH)
yHAL = col(27.94, HAL); yPWR = {'HALOW_PWR_EN': 66.04, 'C5_PWR_EN': 71.12}; yC5 = {**col(91.44, C5A), **col(106.68, C5B)}
yGPS = col(132.08, GPS)
L, M, R = 15.24, 71.12, 130.81
wL, wM, wR = 33.02, 35.56, 33.02
# name: (x, y, w, h, {pin: (edge, pos)})
SHEETS = {
    'USB and Charger': (L, 22.86, wL, 27.94, {**{n: ('R', y) for n, y in yUSB.items()}, 'TS': ('R', 45.72), 'SDRV': ('R', 48.26)}),
    'Battery': (L, 58.42, wL, 10.16, {'SDRV': ('R', 60.96), 'TS': ('R', 63.5)}),
    'microSD': (L, 78.74, wL, 25.4, {n: ('R', y) for n, y in ySD.items()}),
    'Expansion': (L, 111.76, wL, 73.66, {**{n: ('R', y) for n, y in yEXP.items()}, **{n: ('R', y) for n, y in yETH.items()}}),
    'SoC': (M, 22.86, wM, 119.38, {**{n: ('L', y) for n, y in {**yUSB, **ySD, **yEXP}.items()},
                                   **{n: ('R', y) for n, y in {**yHAL, **yPWR, **yC5, **yGPS}.items()}}),
    'SoC Power': (M, 152.4, wM, 38.1, {**{n: ('L', y) for n, y in yETH.items()},
                                        'GPS_PWR_EN': ('R', 157.48), 'C5_DATA_READY': ('R', 160.02), 'HALOW_FEM_EN': ('R', 162.56)}),
    'HaLow': (R, 22.86, wR, 30.48, {**{n: ('L', y) for n, y in yHAL.items()}, 'HALOW_ANT': ('R', 27.94)}),
    'Radio Power': (R, 60.96, wR, 15.24, {**{n: ('L', y) for n, y in yPWR.items()}, 'HALOW_FEM_EN': ('R', 68.58)}),
    'ESP32-C5': (R, 86.36, wR, 33.02, {**{n: ('L', y) for n, y in yC5.items()}, 'C5_DATA_READY': ('R', 104.14)}),
    'GPS': (R, 127.0, wR, 17.78, {**{n: ('L', y) for n, y in yGPS.items()}, 'GPS_PWR_EN': ('L', 142.24)}),
    'Antenna': (175.26, 22.86, 30.48, 10.16, {'HALOW_ANT': ('L', 27.94)}),
    'Power': (213.36, 22.86, 30.48, 10.16, {}),
    'Hold-off': (251.46, 22.86, 30.48, 10.16, {}),
}
EDGE = {'L': (180, 'left'), 'R': (0, 'right'), 'T': (90, 'right'), 'B': (270, 'left')}

def setat(blk, x, y, ang=None):
    if ang is None: return re.sub(r'\(at [-\d.]+ [-\d.]+( [-\d.]+)?\)', lambda m: '(at %s %s%s)' % (fmt(x), fmt(y), m.group(1) or ''), blk, count=1)
    return re.sub(r'\(at [-\d.]+ [-\d.]+( [-\d.]+)?\)', '(at %s %s %s)' % (fmt(x), fmt(y), ang), blk, count=1)

out = []; last = 0; seen = set()
for a, b, k in items(s):
    if k != 'sheet': continue
    blk = s[a:b]; name = re.search(r'\(property "Sheetname" "([^"]+)"', blk).group(1)
    x, y, w, h, pins = SHEETS[name]; seen.add(name)
    head = blk[:blk.index('(property')]
    head = setat(head, x, y); head = re.sub(r'\(size [-\d.]+ [-\d.]+\)', '(size %s %s)' % (fmt(w), fmt(h)), head)
    body = blk[len(head) if False else blk.index('(property'):]
    for fname, (fx, fy) in (('Sheetname', (x, y - 0.762)), ('Sheetfile', (x, y + h + 0.762))):
        i = body.index('(property "%s"' % fname); e = close(body, i)
        body = body[:i] + setat(body[i:e], fx, fy, 0) + body[e:]
    for pm in list(re.finditer(r'\(pin "([^"]+)" \w+', body))[::-1]:
        pn = pm.group(1); i = pm.start(); e = close(body, i); pb = body[i:e]
        edge, pos = pins[pn]; ang, just = EDGE[edge]
        px, py = {'L': (x, pos), 'R': (x + w, pos), 'T': (pos, y), 'B': (pos, y + h)}[edge]
        pb = setat(pb, px, py, ang); pb = re.sub(r'\(justify \w+\)', '(justify %s)' % just, pb)
        body = body[:i] + pb + body[e:]
        pins = dict(pins); pins.pop(pn)
    assert not pins, (name, pins)
    out.append(s[last:a] + head + body); last = b
out.append(s[last:]); s = ''.join(out)
assert seen == set(SHEETS), set(SHEETS) - seen

def pinxy(name, pin):
    x, y, w, h, pins = SHEETS[name]; edge, pos = pins[pin]
    return {'L': (x, pos), 'R': (x + w, pos), 'T': (pos, y), 'B': (pos, y + h)}[edge]
WIRES = []
def W(*pts):
    for p, q in zip(pts, pts[1:]):
        assert p[0] == q[0] or p[1] == q[1], (p, q); WIRES.append((p, q))
def link(a, b, pin, via=()): W(pinxy(a, pin), *via, pinxy(b, pin))
for n in USB: link('USB and Charger', 'SoC', n)
link('USB and Charger', 'Battery', 'TS', via=((53.34, 45.72), (53.34, 63.5)))
link('USB and Charger', 'Battery', 'SDRV', via=((50.8, 48.26), (50.8, 60.96)))
for n in SD: link('microSD', 'SoC', n)
for n in EXP: link('Expansion', 'SoC', n)
for n in ETH: link('Expansion', 'SoC Power', n)
for n in HAL: link('SoC', 'HaLow', n)
for n in yPWR: link('SoC', 'Radio Power', n)
for n in yC5: link('SoC', 'ESP32-C5', n)
for n in GPS: link('SoC', 'GPS', n)
link('HaLow', 'Antenna', 'HALOW_ANT')
link('SoC Power', 'GPS', 'GPS_PWR_EN', via=((118.11, 157.48), (118.11, 142.24)))
link('ESP32-C5', 'SoC Power', 'C5_DATA_READY', via=((166.37, 104.14), (166.37, 160.02)))
link('Radio Power', 'SoC Power', 'HALOW_FEM_EN', via=((168.91, 68.58), (168.91, 162.56)))

s = strip(s, ('wire', 'junction', 'text', 'rectangle'))
add = ''.join(wire(p, q) for p, q in WIRES)
# system architecture graphic (project rules "Architecture"; requirements G-1, N-1, N-3, N-4, G-? GPS)
add += frame(174.0, 39.0, 283.0, 108.0, 'System Architecture')
B = lambda x0, y0, x1, y1, l, **k: gfx.box(x0, y0, x1, y1, l, size=1.27, **k)
add += B(177.8, 42.0, 209.8, 50.0, ['HaLow HT-HC01 V2', '802.11s, 902–928 MHz'])
add += B(213.0, 42.0, 245.0, 50.0, ['ESP32-C5', 'ESP-NOW + hotspot, 2.4 GHz'])
add += B(248.2, 42.0, 280.2, 50.0, ['GPS ATGM336H', 'NMEA + 1PPS'])
add += gfx.rect(176.5, 54.5, 281.5, 87.0, dash=True)
add += text('RV1106G3, Linux', 240.0, 59.5, size=1.27, bold=True, italic=True, just='left bottom')
for xa, lab in ((193.8, 'SDIO'), (229.0, 'SPI1: Ethernet frames')):
    add += gfx.arrow(xa, 50.0, xa, 62.0, head=0.8); add += text(lab, xa + 1.0, 53.3, size=1.27, italic=True, just='left bottom')
add += gfx.arrow(264.2, 50.0, 264.2, 62.0, head=0.8); add += text('UART, PPS', 265.2, 53.3, size=1.27, italic=True, just='left bottom')
add += B(185.0, 62.0, 238.0, 70.0, ['batman-adv (BATMAN_V)', 'joins every radio link into bat0'])
add += B(248.2, 62.0, 280.2, 70.0, ['position + UTC', 'GPS-timed wake (F-6)'])
add += gfx.arrow(211.5, 70.0, 211.5, 76.0, head=0.8)
add += B(185.0, 76.0, 238.0, 84.0, ['Linux bridge', 'bat0 + usb0'])
add += gfx.arrow(211.5, 84.0, 211.5, 92.0, head=0.8, both=True); add += text('USB-C, USB 2.0 gadget', 212.5, 89.5, size=1.27, italic=True, just='left bottom')
add += B(185.0, 92.0, 238.0, 100.0, ['Laptop', 'usb0: CDC-NCM / RNDIS'])
for i, t in enumerate(['path selection stays in', 'batman-adv; the ESP32-C5', 'sends and receives only', 'single-hop frames']):
    add += text(t, 247.0, 73.5 + 2.2 * i, size=1.27, italic=True, just='left bottom')
# decisions and constraints (project rules, docs/requirements.md, production README)
add += frame(174.0, 112.0, 283.0, 162.0, 'LinkNode')
add += hnotes(176.54, 146.0, [
    ('Goal', 'one layer-2 mesh across sub-GHz and 2.4 GHz (G-1), as cheap as possible'),
    ('', '(owner, 2026-11-20); every part judged by unit cost first, then power'),
    ('Parts', 'LCSC part number on every BOM line; RV1106G3 chip-down, boots'),
    ('', 'from microSD only; HaLow on SDIO, ESP32-C5 on SPI1, GPS on UART'),
    ('Power', '1S 18650 cells in parallel, 2 planned (Q-5); BQ25798 charger;'),
    ('', '5 V system bus (TPS61089), one TLV62569 per rail'),
    ('Cold start', 'a dead node charges itself from solar, no user, USB or'),
    ('', 'firmware (P-8); load on at ≈ 3.6 V, off at ≈ 3.3 V (P-9)'),
    ('Solar', 'panel is the user\'s choice (P-11); firmware sets the duty cycle (F-6)'),
    ('Board', '80 × 74 mm, 4 layers, PCBWay standard stack-up (T89, option B)'),
    ('Check on board 1', 'listening power ≈ 1.2 W from the battery (T19 budget)'),
], align=True, pitch=2.54)
s = insert(s, add)
open(DST, 'w').write(s)
print('saved', DST, len(WIRES), 'wires')
