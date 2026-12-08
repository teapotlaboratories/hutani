"""T121: Expansion sheet redraw (from main's sheet; re-runnable). usage: python3 expansion.py [destdir=f4]
Netlist must stay identical. FPC contacts are one unit per pin (test-point style): signal pins sit inline on their
rows, the GND / 3V3 / 5V pins are gathered into vertical combs with one power symbol per group."""
import sys, shutil, re; sys.path.insert(0, '.')
from redraw import Redraw
from sed import frame, text, norm_fields, items, close, fmt, set_field
from f4lib import fd_wrap, vnotes, hnotes, table, fpc_rows
D = sys.argv[1] if len(sys.argv) > 1 else 'f4'
SRC = '../../hardware/kicad/expansion.kicad_sch'; DST = D + '/expansion.kicad_sch'
shutil.copy(SRC, DST)
R = Redraw(DST, pwr_base=10000 + 500 * 13)
P = R.place; W = R.w; Fd = fd_wrap(R)
G = lambda x, y, rot=0: R.pwr('GND', x, y, rot)
HL = lambda name, x, y: R.label('hierarchical_label', name, x, y)
UNIT = {}  # (ref, unit) -> dict(ref=(x, y), val=(x, y) or None)
def unit_of(ref, num):
    for k, d in R.sym.items():
        if k[0] == ref and any(q['num'] == num and q['unit'] == d['unit'] for q in R.lib[d['lib']]): return k[1]
    raise KeyError(ref + '.' + num)
def pad(ref, num, x, y, rot=0):
    u = unit_of(ref, num); P(ref, x, y, rot=rot, unit=u); return R.p(ref, num, u)

def esd(U, xu, yu, left, right, nc=()):
    """flow-through ESD block. left/right = list of (row 0/1, label, part(ref, kind) or None, (J, pin))."""
    P(U, xu, yu)
    G(xu, yu + 12.7)
    for n in nc: R.nc(U, n)
    for side, rows in ((-1, left), (1, right)):
        for row, lab, part, (J, jn) in rows:
            y = yu - 2.54 if row == 0 else yu + 2.54
            pin = ('1' if row == 0 else '2') if side < 0 else ('4' if row == 0 else '5')
            tie = {'1': '10', '2': '9', '4': '7', '5': '6'}[pin]
            W(U + '.' + tie, U + '.' + pin)
            xl = xu + side * 38.1
            pad(J, jn, xu + side * 17.78, y, 0 if row == 0 else 180)
            if part:
                ref, kind = part
                if kind == 'C':
                    P(ref, xu + side * 27.94, y, rot=90); Fd(ref, 'top' if row == 0 else 'bottom', dy=-0.6 if row == 0 else 0.6)
                else:  # pull-up resistor to VCC_3V3, body above row 0 / below row 1
                    yc = y - 2.54 if row == 0 else y + 2.54
                    P(ref, xu + side * 27.94, yc, rot=0); Fd(ref, 'left' if side < 0 else 'right', dy=-1.27 if row == 0 else 0)
                    if row == 0: R.pwr('VCC_3V3', xu + side * 27.94, y - 5.08)
                    else: R.pwr('VCC_3V3', xu + side * 27.94, y + 5.08, 180)
            if part and part[1] == 'C':
                xc = xu + side * 27.94
                W((xl, y), (xc + side * 2.54, y)); W((xc - side * 2.54, y), U + '.' + pin)
            else:
                W((xl, y), U + '.' + pin)
            HL(lab, xl, y)

# ---------------- FPC A (J1001), frame 14,14 - 283,114
X1 = 69.85
esd('U1001', X1, 27.94, [(0, 'EXP_GPIO1_C7', None, ('J1001', '18')), (1, 'EXP_GPIO1_B1', None, ('J1001', '19'))], [], nc=('4', '5', '6', '7'))
esd('U1002', X1, 57.15, [(0, 'SPI0_CS0', None, ('J1001', '9')), (1, 'SPI0_CLK', None, ('J1001', '10'))],
    [(0, 'SPI0_MOSI', None, ('J1001', '11')), (1, 'SPI0_MISO', None, ('J1001', '12'))])
esd('U1003', X1, 88.9, [(0, 'I2C0_SDA', ('R1007', 'R'), ('J1001', '14')), (1, 'I2C0_SCL', ('R1008', 'R'), ('J1001', '15'))],
    [(0, 'I2C2_SDA', ('R1005', 'R'), ('J1001', '16')), (1, 'I2C2_SCL', ('R1006', 'R'), ('J1001', '17'))])
xl = 147.32
for i, (lab, r, jn) in enumerate((('ETH_TXP', 'R1001', '1'), ('ETH_TXN', 'R1002', '2'), ('ETH_RXP', 'R1003', '4'), ('ETH_RXN', 'R1004', '5'))):
    y = 27.94 + 10.16 * i
    P(r, xl + 10.16, y, rot=90); Fd(r, 'above')
    pad('J1001', jn, xl + 22.86, y, 0)
    W((xl, y), r + '.1'); W(r + '.2', (xl + 22.86, y)); HL(lab, xl, y)

def comb(J, x, y0, pins, net, top=True, cap=None, val_left=False):
    """vertical comb: pads (rot 90, pad to the left) every 5.08 mm from y0 on a rail at x; power symbol above or below."""
    ys = [y0 + 5.08 * i for i in range(len(pins))]
    for jn, y in zip(pins, ys):
        u = unit_of(J, jn); P(J, x, y, rot=90, unit=u)
        UNIT[(J, u)] = dict(ref=(x - 8.89, y), val=(((x - 8.89, y + 3.3) if val_left else (x + 2.3 + 1.1 * len(cap) / 2, y)) if (cap and jn == 'MP') else None))
    if top:
        W((x, y0 - 2.54), (x, ys[-1])); R.pwr(net, x, y0 - 2.54)
    else:
        W((x, y0), (x, ys[-1] + 2.54)); G(x, ys[-1] + 2.54)

comb('J1001', 198.12, 27.94, ['24', '23'], 'VCC5V0_SYS')
comb('J1001', 198.12, 45.72, ['7', '8'], 'VCC_3V3')
comb('J1001', 198.12, 60.96, ['3', '6', '13', '20', '21', '22', 'MP'], 'GND', top=False, cap='FPC A 24P', val_left=True)

# ---------------- FPC B (J1002), frame 14,118 - 175,198
esd('U1006', X1, 132.08, [(0, 'MIC0N', ('C1001', 'C'), ('J1002', '17')), (1, 'MIC0P', ('C1002', 'C'), ('J1002', '16'))],
    [(0, 'MIC1N', ('C1003', 'C'), ('J1002', '14')), (1, 'MIC1P', ('C1004', 'C'), ('J1002', '13'))])
esd('U1007', X1, 162.56, [(0, 'LINEOUT', None, ('J1002', '24'))], [(0, 'MICBIAS', None, ('J1002', '21'))], nc=('2', '9', '5', '6'))
comb('J1002', 135.89, 124.46, ['1', '2', '5', '6', '7', '8', '9', '12'], 'GND', top=False)
comb('J1002', 157.48, 124.46, ['15', '18', '19', '20', '22', '23', 'MP'], 'GND', top=False, cap='FPC B 24P')
comb('J1002', 135.89, 177.8, ['10', '11'], 'VCC_3V3')
comb('J1002', 157.48, 177.8, ['3', '4'], 'VCC5V0_SYS')

F = ''
F += frame(14, 14, 208, 114, 'FPC A Expansion (J1001)')
nt, _ = vnotes(124.46, 68.58, [
    ('Function', ['breakout for user boards on a 24-pin 0.5 mm FPC, bottom', 'side under the GPS, opening north, pin 1 west (H-17)']),
    ('Settings', ['I2C0/I2C2 4.7k pull-ups to VCC_3V3; Ethernet raw from', 'the FEPHY through 0R × 4 (HDG Table 2-11), 100 Ω diff;',
                  '3V3 and 5V unswitched: 0.5 A total at most (H-17)']),
    ('Decision', ['two bottom FPCs replace the 35 pogo pads (owner, T55,', '2026-11-24); no header, no power switches (cost);',
                  'TPD4E05U06 ESD on every signal line; routed last']),
    ('Check on board 1', ['VCC_3V3 drop at the FPC: 43 mm of 0.12 mm track (T117)'])])
F += nt
F += frame(14, 118, 175, 198, 'FPC B Audio (J1002)')
F += hnotes(16.51, 195.46, [('Function', 'codec audio only (owner, 2026-11-24, H-17): MIC0/MIC1, LINEOUT, MICBIAS'),
                           ('Settings', '1 µF series caps C1001-C1004 (HDG Table 2-12); ESD on every line'),
                           ('Decision', 'FPC B GPIOs dropped; the 2 expansion GPIOs are on FPC A'),
                           ('Check on board 1', 'record and play through a user board')], align=True)
# pinout tables, built from the netlist
F += frame(212, 14, 285, 162, 'FPC Pinouts')
def ptab(J, x, y):
    m = fpc_rows('net_main.net', J)
    rows = [('Pin', 'Signal', 'Pin', 'Signal')] + [(str(i), m[str(i)], str(i + 12), m[str(i + 12)]) for i in range(1, 13)] + [('MP', m['MP'] + ' (tabs)', '', '')]
    return table(x, y, [7.0, 26.0, 7.0, 26.0], rows)
F += text('J1001 FPC A: pin 1 west, opens north', 214.54, 19.05, size=1.27, bold=True, just='left bottom')
tb, h = ptab('J1001', 214.54, 21.59); F += tb
F += text('J1002 FPC B: pin 1 east, opens south', 214.54, 74.93, size=1.27, bold=True, just='left bottom')
tb, h = ptab('J1002', 214.54, 77.47); F += tb
nt, _ = vnotes(214.54, 129.54, [
    ('Notes', ['both connectors: JUSHUO AFC07-S24ECC-00 (C11092)', 'cable: 24-pin 0.5 mm FFC, e.g. LCSC C20060',
               '"via" = series part on the board side of the pin', 'source: H-17 and this sheet\'s netlist'])])
F += nt
R.add(F)
t = R.save()

# per-unit field placement for the comb units (Redraw keys fields by reference only)
def unit_fields(t):
    out = []; last = 0
    for a, b, k in items(t):
        if k != 'symbol': continue
        blk = t[a:b]
        m = re.search(r'\(property "Reference" "([^"]+)"', blk); un = re.search(r'\(unit (\d+)\)', blk)
        key = (m.group(1), int(un.group(1)) if un else 1)
        if key not in UNIT: continue
        spec = UNIT[key]
        def setp(nb, name, xy):
            pst = nb.index('(property "%s"' % name); pe = close(nb, pst); pb = nb[pst:pe]
            pb = re.sub(r'\(at [-\d.]+ [-\d.]+( [-\d.]+)?\)', '(at %s %s 90)' % (fmt(xy[0]), fmt(xy[1])), pb, count=1)
            pb = re.sub(r'\s*\(justify[^)]*\)', '', pb)
            return nb[:pst] + pb + nb[pe:]
        nb = setp(blk, 'Reference', spec['ref'])
        if spec['val']: nb = setp(nb, 'Value', spec['val'])
        out.append(t[last:a] + nb); last = b
    out.append(t[last:]); return ''.join(out)
t = unit_fields(t)
for u_ in ('U1001', 'U1002', 'U1003', 'U1006', 'U1007'): t = set_field(t, u_, 'Reference', dy=-0.3)
open(DST, 'w').write(norm_fields(t))
print('saved', DST)
