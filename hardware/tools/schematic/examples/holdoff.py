"""T121: Hold-off sheet redraw (from main's sheet; re-runnable). Usage: python3 holdoff.py [destdir=f2]. Netlist must stay identical."""
import sys, shutil, re; sys.path.insert(0, '.')
from redraw import Redraw
from sed import frame, norm_fields, items, close, fmt, text
import gfx
from notes2 import notes
D = sys.argv[1] if len(sys.argv) > 1 else 'f2'
SRC = '../../hardware/kicad/holdoff.kicad_sch'; DST = D + '/holdoff.kicad_sch'
shutil.copy(SRC, DST)
# main's U30 unit 2 carries its (mirror x) at the end of the block, where redraw.py does not see it; drop it here
_t = open(DST).read(); _o = []; _l = 0
for _a, _b, _k in items(_t):
    _blk = _t[_a:_b]
    if _k == 'symbol' and '(property "Reference" "U30"' in _blk and '(unit 2)' in _blk[:_blk.index('(property')]:
        _blk = re.sub(r'\)\s*\(mirror x\)\s*\)$', '))', _blk)
        _o.append(_t[_l:_a] + _blk); _l = _b
_o.append(_t[_l:]); open(DST, 'w').write(''.join(_o))
R = Redraw(DST, pwr_base=15000)
P = R.place; W = R.w; Fd = R.fld; G = lambda x, y, rot=0: R.pwr('GND', x, y, rot)
U = lambda unit, num: R.p('U30', num, unit=unit)

# ---------------- A. hold-off comparator + VSYS switch (frame 14,14 - 170,110)
# VBAT divider and filter
R.pwr('VBAT', 25.4, 30.48)
P('R301', 25.4, 35.56, rot=0); Fd('R301', 'left'); W((25.4, 30.48), 'R301.1')
P('R302', 25.4, 45.72, rot=0); Fd('R302', 'left'); G(25.4, 48.26)
W('R301.2', 'R302.1')
P('C301', 33.02, 43.18, rot=0); Fd('C301', 'rc'); G(33.02, 45.72)
# comparators: U30A (+ top) and U30B (mirrored: - top, + bottom); the reference sits between them
P('U30', 91.44, 43.18, rot=0, mirror=None, unit=1)
P('U30', 91.44, 78.74, rot=0, mirror='x', unit=2)
W((25.4, 40.64), U(1, '3'))
W((43.18, 40.64), (43.18, 88.9)); W((43.18, 81.28), U(2, '5'))
# reference: VSYS - R303 - K (REF tied), R304/R305 halve it
R.pwr('VSYS', 60.96, 50.8)
P('R303', 60.96, 53.34, rot=0); Fd('R303', 'left')
P('U31', 60.96, 63.5, rot=90, mirror='y'); Fd('U31', 'left', dx=-2)
W('R303.2', 'U31.2'); G(60.96, 66.04)
W('U31.1', (66.04, 63.5), (66.04, 58.42))
P('R304', 71.12, 58.42, rot=90); Fd('R304', 'above', dy=-0.25); W((60.96, 58.42), 'R304.1')
W('R304.2', (81.28, 58.42))
W(U(1, '2'), (81.28, 45.72), (81.28, 76.2), U(2, '6'))
P('R305', 76.2, 63.5, rot=0); Fd('R305', 'left'); W((76.2, 58.42), 'R305.1'); G(76.2, 66.04)
# hysteresis
P('R309', 73.66, 88.9, rot=90); Fd('R309', 'below')
W(U(2, '7'), (101.6, 78.74), (101.6, 88.9), 'R309.2'); W('R309.1', (43.18, 88.9))
# Q10: comparator output inverted, pulls the Q9 gate low
P('Q10', 116.84, 43.18, rot=0, mirror=None); Fd('Q10', 'right', dx=3)
W(U(1, '1'), 'Q10.1'); G(119.38, 48.26)
P('R306', 104.14, 38.1, rot=0); Fd('R306', 'left'); R.pwr('VSYS', 104.14, 35.56); W('R306.2', (104.14, 43.18))
# Q9 switch VSYS -> VSYS_SW, gate held up by R308 / C302
R.pwr('VSYS', 111.76, 25.4)
P('Q9', 144.78, 27.94, rot=90, mirror='y'); Fd('Q9', 'top', dy=-4.2)
W((111.76, 25.4), 'Q9.2')
P('C302', 119.38, 27.94, rot=0); Fd('C302', 'rc'); P('R308', 132.08, 27.94, rot=0); Fd('R308', 'rc')
W('C302.2', (119.38, 33.02), (144.78, 33.02), 'Q9.1'); W('R308.2', (132.08, 33.02))
P('R307', 144.78, 35.56, rot=0); Fd('R307', 'rc')
W('Q10.3', (147.32, 38.1), (147.32, 50.8))
# Q12: VBUS bypass (USB always starts the node)
P('Q12', 144.78, 55.88, rot=0, mirror=None); Fd('Q12', 'right', dx=3); G(147.32, 60.96)
P('R310', 132.08, 55.88, rot=90); Fd('R310', 'above', dy=-0.25); W('R310.2', 'Q12.1'); W((124.46, 55.88), 'R310.1'); R.pwr('VBUS', 124.46, 55.88, 90)
P('R311', 137.16, 60.96, rot=0); Fd('R311', 'left'); W((137.16, 55.88), 'R311.1'); G(137.16, 63.5)
W('Q9.3', (165.1, 25.4)); P('TP31', 154.94, 25.4, rot=0); Fd('TP31', 'top', dy=-1.0); R.pwr('PWR_FLAG', 160.02, 25.4); R.pwr('VSYS_SW', 165.1, 25.4)

# ---------------- B. comparator supply (frame 174,14 - 236,58)
P('U30', 208.28, 35.56, rot=0, mirror=None, unit=3)
W(U(3, '8'), (205.74, 22.86)); R.pwr('VSYS', 205.74, 22.86)
G(205.74, 43.18)
P('C304', 193.04, 35.56, rot=0); Fd('C304', 'left')
W('C304.1', (193.04, 25.4), (205.74, 25.4)); G(193.04, 38.1)

F = ''
N = lambda x, y, rows, pitch=1.9, col=None: notes(x, y, rows, size=1.0, pitch=pitch, col=col)[0]
F += frame(14, 14, 174, 118, 'Battery Hold-off') + N(16.5, 102.0, [
    ('Function', 'keeps the 5 V boost off until the battery has charged (P-8 cold start): Q9 switches VSYS → VSYS_SW.'),
    ('Settings', 'U31 TL432 1.25 V (UMW TL432 p.1), halved by R304/R305 = 0.625 V at both comparators.'),
    ('', 'U30A: divider > 0.625 V → Q10 on → Q9 gate low → VSYS_SW on. U30B adds R309 across R302 while off.'),
    ('', 'C301 1 µF with R301 ‖ R302 (81k): τ ≈ 81 ms, rides through TX dips (T117 S4).'),
    ('Bypass', 'Q12 pulls the Q9 gate low from VBUS, so a laptop always starts the node (P-13).')])
F += frame(178, 14, 285, 58, 'Comparator Supply') + N(180.5, 50.7, [
    ('Function', 'LM2903 U30 (both units) from VSYS, C304 100 nF.'),
    ('Check on board 1', 'node-off drain (budget 0.64 mA).')])

# ---------------- C. hysteresis chart (frame 14,122 - 174,198)
ax, m = gfx.axes(32.0, 130.0, 124.0, 34.0, (3.0, 4.0), (0, 1.0),
                 [(3.0, '3.0'), (3.2, '3.2'), (3.4, '3.4'), (3.6, '3.6'), (3.8, '3.8'), (4.0, '4.0 V')],
                 [(0, 'off'), (1.0, 'on')], '', 'VSYS_SW', xgap=1.6, ygap=1.6)
ax += text('VBAT', 32.0 + 62.0, 130.0 + 34.0 + 6.0, size=1.0, italic=True, just='')
C = ax
lo, hi = 0.12, 0.88
C += gfx.plot(m, [(3.0, lo), (3.629, lo)], 0.35) + gfx.plot(m, [(3.325, hi), (4.0, hi)], 0.35)
x0, y0 = m(3.629, lo); x1, y1 = m(3.629, hi); C += gfx.arrow(x0, y0, x1, y1, 0.35)
x0, y0 = m(3.325, hi); x1, y1 = m(3.325, lo); C += gfx.arrow(x0, y0, x1, y1, 0.35)
x0, y0 = m(3.12, lo); C += gfx.arrow(x0 - 4.0, y0, x0 + 4.0, y0, 0.35)
x0, y0 = m(3.85, hi); C += gfx.arrow(x0 + 4.0, y0, x0 - 4.0, y0, 0.35)
C += text('rising: on at 3.63 V', m(3.64, lo)[0] + 1.2, m(3.64, lo)[1] - 1.0, size=1.0, just='left bottom')
C += text('falling: off at 3.32 V', m(3.325, hi)[0] - 1.2, m(3.325, hi)[1] - 1.0, size=1.0, just='right bottom')
xs, ys = m(3.4, 0.0); xt, yt = m(3.4, 0.55); C += gfx.line(xs, ys, xt, yt, 0.15, dash=True)
C += text('F-5 shutdown 3.4 V', xt + 1.0, yt + 0.4, size=1.0, italic=True, just='left bottom')
F += C + N(16.5, 177.2, [
    ('Off', '0.625 V × (432k + 100k) / 100k = 3.325 V (U30B output open).'),
    ('On', 'R302 ‖ R309 = 89.9k: 0.625 V × (432k + 89.9k) / 89.9k = 3.629 V.'),
    ('Decision', 'on ≈ 3.6 V, off ≈ 3.3 V (owner 2026-11-20, P-9); designed 3.63 / 3.32 V, about ±2 %.'),
    ('Check on board 1', 'both thresholds with a bench supply on VBAT, rising and falling.')])
F += frame(14, 122, 174, 198, 'Hold-off Hysteresis')

# ---------------- D. design notes (frame 178,62 - 285,162)
F += N(180.5, 68.0, [
    ('Why VSYS, not EN', 'with EN low the TPS61089 stops switching,'),
    ('', 'but VIN still reaches VOUT through the high-side'),
    ('', 'body diode (TPS61089 §8.3.2 p.10). Gating EN alone'),
    ('', 'would leave the 5 V rail at VBAT, so Q9 cuts VSYS_SW.'),
    ('Why 0.3 V gap', 'covers battery sag under TX peaks; the off'),
    ('', 'threshold is the cut-off the BQ25798 lacks (P-9).'),
    ('USB', 'VBUS overrides the hold-off through Q12 (P-13);'),
    ('', 'with USB the charger feeds the system first.'),
    ('Firmware', 'shut down cleanly at 3.4 V from the charger ADC,'),
    ('', 'then ship mode (F-5); 3.32 V is only the backstop.'),
    ('Off drain', 'node off (hold-off open) 0.64 mA ≈ 2.4 mW'),
    ('', '(docs/power-budget.md).'),
    ('Check on board 1', 'VBAT droop at HaLow TX near 3.5 V'),
    ('', '(T117 S4: margin to the 3.32 V cut).')], pitch=2.2, col=197.0)
F += frame(178, 62, 285, 112, 'Design Notes')
R.add(F)
t = R.save()
t = norm_fields(t)

# U30 unit fields (redraw.fld is per reference, so place the three units here)
def unit_fields(t, unit, ref_xy, val_xy):
    out = []; last = 0
    for a, b, k in items(t):
        if k != 'symbol': continue
        blk = t[a:b]
        if '(property "Reference" "U30"' not in blk or not re.search(r'\(unit %d\)' % unit, blk): continue
        for name, (x, y) in (('Reference', ref_xy), ('Value', val_xy)):
            pst = blk.index('(property "%s"' % name); pe = close(blk, pst); pb = blk[pst:pe]
            pb = re.sub(r'\(at [-\d.]+ [-\d.]+( [-\d.]+)?\)', '(at %s %s 0)' % (fmt(x), fmt(y)), pb, count=1)
            pb = re.sub(r'\s*\(justify[^)]*\)', '', pb)
            blk = blk[:pst] + pb + blk[pe:]
        out.append(t[last:a] + blk); last = b
    out.append(t[last:]); return ''.join(out)
t = unit_fields(t, 1, (91.44, 35.56), (91.44, 50.8))
t = unit_fields(t, 2, (91.44, 71.12), (91.44, 86.36))
t = unit_fields(t, 3, (213.36, 34.29), (213.36, 36.83))
open(DST, 'w').write(t)
print('saved', DST)
