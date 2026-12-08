"""T121: ESP32-C5 sheet redraw (from main's sheet; re-runnable; argv[1] = destination project dir, default f3)."""
import sys; sys.path.insert(0, '.')
from f3lib import start, finish, frame, wrap, old_texts, nblock, link
R = start('esp32c5.kicad_sch', 8)
P = R.place; W = R.w; Fd = R.fld; G = lambda x, y, rot=0: R.pwr('GND', x, y, rot)
HL = 'hierarchical_label'
note = old_texts(R)[0]

# ---------------- module (frame 14,44 - 200,152)
UX, UY = 152.4, 99.06
P('U801', UX, UY); Fd('U801', 'bottom', dy=36.83)
xl, xr = 96.52, 119.38
for num, name in (('8', 'C5_SPI_CLK'), ('9', 'C5_SPI_MOSI'), ('4', 'C5_SPI_MISO'), ('12', 'C5_SPI_CS'), ('21', 'C5_HANDSHAKE'),
                  ('23', 'C5_DATA_READY'), ('25', 'C5_UART_TX'), ('24', 'C5_UART_RX'), ('3', 'C5_EN'), ('15', 'C5_BOOT')):
    L = R.p('U801', num)[1]; W((xl, L), 'U801.' + num); R.label(HL, name, xl, L, 180)
ye = R.p('U801', '3')[1]
P('R801', xr, ye - 2.54, rot=0); Fd('R801', 'right', dy=-1.27); R.pwr('VCC3V3_C5', xr, ye - 5.08, 90)
P('C801', 111.76, ye + 2.54, rot=0); Fd('C801'); G(111.76, ye + 5.08)
yb = R.p('U801', '15')[1]
P('R802', xr, yb - 2.54, rot=0); Fd('R802', 'right', dy=-1.27); R.pwr('VCC3V3_C5', xr, yb - 5.08, 90)
# 3V3 decoupling
yr = 58.42
R.pwr('VCC3V3_C5', 116.84, yr - 2.54); W((116.84, yr - 2.54), (116.84, yr), (UX, yr), 'U801.2')
P('C802', 129.54, yr + 2.54, rot=0); Fd('C802'); G(129.54, yr + 5.08)
P('C803', 142.24, yr + 2.54, rot=0); Fd('C803'); G(142.24, yr + 5.08)
G(UX, R.p('U801', '1')[1])

# ---------------- 5 V stitching caps (frame 204,44 - 285,92)
ys = 60.96
R.pwr('VCC5V0_SYS', 213.36, ys); W((213.36, ys), (248.92, ys))
for i, c in enumerate(('C804', 'C805', 'C806')):
    x = 223.52 + 12.7 * i; P(c, x, ys + 2.54, rot=0); Fd(c); G(x, ys + 5.08)

F = frame(14, 44, 200, 152, 'ESP32-C5-WROOM-1U')
F += nblock(17, 138, [('Settings', [
    'EN: R801 10k + C801 1 uF RC delay (WROOM-1U datasheet p.50). BOOT = IO28: high (R802 10k) = SPI boot, low at reset = download boot (Table 4-3 p.18). '
    "3V3: 3.0-3.6 V (Table 6-2 p.32), C802 22 uF + C803 100 nF as in Fig 9-2. Antenna: the module's own U.FL (ANT1, the default); ANT2 unused (p.50)."])],
    n=78, pitch=1.9)[0]
F += frame(204, 44, 285, 92, '5 V Stitching')
F += nblock(207, 76, [('Function', [note])], n=34, pitch=1.9)[0]

# ---------------- SoC link (frame 204,96 - 285,164)
F += frame(204, 96, 285, 164, 'SoC Link')
d, yb = link(206.74, 282.94, 99.06, ['RV1106'], ['ESP32-C5'], [
    ('SPI1 CLK, MOSI, CS (SoC master)', '>'), ('SPI1 MISO', '<'), ('HANDSHAKE', '<'), ('DATA_READY (wakes the SoC)', '<'),
    ('UART5 (console, esptool)', '<>'), ('EN, BOOT (open drain)', '>')], bw=12.7, pitch=5.08)
F += d
F += nblock(207, yb + 4.5, [('Context', ['SPI carries Ethernet frames. The C5 only sends and receives single-hop frames; batman-adv picks the path.'])],
            n=62, pitch=1.9)[0]

# ---------------- role, settings, decisions (frame 14,14 - 285,40)
F += frame(14, 14, 285, 40, 'ESP32-C5 Role and Decisions')
F += nblock(17, 18.5, [
    ('Function', ['Node-to-node link over ESP-NOW on 2.4 GHz (N-3, Q-10; ESP-IDF has no 802.11s). Phone hotspot proposed (N-6, Q-8 open). '
                  'One radio: the mesh link and the hotspot share one band and channel.'])], n=80, pitch=1.9)[0]
F += nblock(110, 18.5, [
    ('Decision', ['Keep the ESP32-C5-WROOM-1U; the C6-MINI-1U was $1.24 cheaper (Q-12, owner 2026-11-20). U.FL to an external antenna (H-3).'])],
    n=78, pitch=1.9)[0]
F += nblock(200, 18.5, [
    ('Settings', ['Reflash from Linux: hold BOOT low, pulse EN low, run esptool over UART5 (docs/rv1106-pinmap.md). '
                  'C5_PWR_EN off at boot; keep the C5 off outside wake windows: RX 87 mA, TX 313 mA peak (power budget).'])], n=74, pitch=1.9)[0]
finish(R, F)
