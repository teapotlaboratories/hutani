"""T121b: Antenna sheet (from main's sheet; re-runnable; argv[1] = destination project dir, default f3).
Compact HaLow filter chain, structured notes, simulated filter response, band plan, antenna placement sketch."""
import sys; sys.path.insert(0, '.')
from f3lib import start, finish, frame, nblock, antenna
import gfx
from sed import text
R = start('antenna.kicad_sch', 9)
P = R.place; W = R.w; Fd = R.fld; G = lambda x, y, rot=0: R.pwr('GND', x, y, rot)

# ---------------- A. filter chain (frame 14,14 - 150,82), 12.7 mm pitch
Y = 33.02; X0 = 30.48; S = 12.7
R.label('hierarchical_label', 'HALOW_ANT', X0, Y, 180)
xs = [X0 + 10.16 + S * i for i in range(6)] + [X0 + 10.16 + S * i + 2.54 for i in (6, 7)]
P('C901', xs[0], Y, rot=90); Fd('C901', 'top', dy=-1.27)
for i, (sh, se) in enumerate((('C902', 'L901'), ('C903', 'L902'), ('C904', None))):
    xsh = xs[1 + 2 * i]; P(sh, xsh, Y + 2.54, rot=0); Fd(sh); G(xsh, Y + 5.08)
    if se: P(se, xs[2 + 2 * i], Y, rot=90); Fd(se, 'top')
P('L903', xs[6], Y + 2.54, rot=0); Fd('L903'); G(xs[6], Y + 5.08)
P('J901', xs[7] + 2.54, Y); Fd('J901', 'top', dy=-1.27); G(xs[7] + 2.54, Y + 5.08)
W((X0, Y), 'C901.1'); W('C901.2', 'L901.1'); W('L901.2', 'L902.1'); W('L902.2', 'J901.1')
for r in ('C902', 'C903', 'C904', 'L903'): W(r + '.1', (R.p(r, '1')[0], Y))

F = frame(14, 14, 150, 86, 'HaLow RF Output Filter')
F += nblock(17, 47, [
    ('Function', ['HaLow 902-928 MHz output: 100 pF DC block (Heltec SDIO reference), then a 5-pole LC low-pass '
                  'for the 3rd harmonic near 2.75 GHz, then J901 U.FL to the enclosure.']),
    ('Decision', ['The 3rd harmonic of 900 MHz falls near 2.7 GHz, next to the 2.4 GHz ESP32-C5 band: low-pass the HaLow '
                  'output and keep the three antennas apart.']),
    ('Check on board 1', ['Tune on the first board (VNA, spectrum analyser); the shunt pads double as the antenna match. '
                          '50 ohm CPWG over solid ground.'])], n=70)[0]

# ---------------- B. simulated response (frame 154,14 - 285,86)
F += frame(154, 14, 285, 86, 'Filter Response (simulated)')
ax, m = gfx.axes(172, 22, 100, 34, (0, 3.6), (-50, 0),
                 [(0.8, '915 MHz (fo)'), (1.9, '1.83 GHz (2fo)'), (3.0, '2.75 GHz (3fo)')],
                 [(0, '0 dB'), (-10, '-10'), (-20, '-20'), (-30, '-30'), (-40, '-40'), (-50, '-50')], xgap=1.6, ygap=1.6)
F += ax
for xc, v, lab in ((0.8, -0.6, '0.3-0.6 dB loss'), (1.9, -20, '-20 dB'), (3.0, -44, '-44 dB')):
    (x0, y0), (x1, y1) = m(xc - 0.22, 0), m(xc + 0.22, v)
    F += gfx.rect(x0, y0, x1, y1)
    F += text(lab, x1 + 1.2, y1 + 0.4, size=1.0, just='left bottom') if v < -1 else text(lab, x1 + 1.2, y0 + 3.2, size=1.0, just='left bottom')
F += nblock(157, 65.5, [('Settings', ['Simulated with LQW15AN8N2 limits (Q >= 25 at 250 MHz, SRF >= 5.5 GHz): 0.3-0.6 dB loss at '
                                      '915 MHz, -20 dB at 2fo, -44 dB at 3fo.'])], n=88)[0]

# ---------------- C. band plan (frame 14,90 - 150,128)
F += frame(14, 90, 150, 130, 'Band Plan')
tb, th = gfx.grid_table(17, 94, [26, 18, 26, 62], [
    ['Band', 'Max TX', 'Channels', 'Status'],
    ['902-928 MHz', '27 dBm', '1/2/4/8 MHz', 'chosen (H-4, owner 2026-11-20)'],
    ['863-870 MHz', '16 dBm', '1 MHz only', 'not used']], row_h=3.81, size=1.0)
F += tb
F += nblock(17, 94 + th + 4, [('Decision', ['R-1: the band and TX power must be legal in the deployment region; '
                                            'the region is still to be confirmed.'])], n=88)[0]

# ---------------- D. antenna placement sketch (frame 154,90 - 285,162)
F += frame(154, 90, 285, 162, 'Antenna Placement')
F += gfx.rect(170, 118, 262, 134)
F += text('LinkNode board (not to scale); masts = U.FL pigtails', 216, 126.5, size=1.0, just='')
for x, lines in ((180, ['HaLow 902-928 MHz', 'U.FL J901 (this sheet)']),
                 (210, ['ESP32-C5 2.4 GHz', 'module U.FL (ANT1)']),
                 (240, ['GPS L1, active', 'U.FL J20 (GPS sheet)'])):
    F += gfx.line(x, 118, x, 108)
    F += antenna(x, 108, [], 1.0)
    F += text(lines[0], x + 1.6, 112.2, size=1.0, just='left bottom')
    F += text(lines[1], x + 1.6, 114.4, size=1.0, just='left bottom')
F += gfx.arrow(183, 101, 207, 101, both=True) + gfx.arrow(213, 101, 237, 101, both=True)
F += text('keep apart', 195, 99.6, size=1.0, just='bottom') + text('keep apart', 225, 99.6, size=1.0, just='bottom')
F += nblock(157, 142, [('Context', ["ESP32-C5 antenna: the module's own U.FL (ANT1). GPS antenna: U.FL on the GPS sheet. "
                                    'Keep the three antennas apart. Q-6 open: which external antennas.'])], n=78)[0]
finish(R, F)
