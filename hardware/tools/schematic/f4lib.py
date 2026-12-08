"""F4 helpers (T121b): field-mode trim and structured note lines with an inline bold heading."""
import sys; sys.path.insert(0, '.')
from sed import text
def fd_wrap(R):
    def Fd(ref, mode='right', dx=0, dy=0, unit=None):
        if mode == 'right': dx -= 0.3
        elif mode == 'left': dx += 0.3
        elif mode == 'above': dy -= 0.25
        elif mode == 'below': dy += 0.25
        R.fld(ref, mode, dx, dy, unit)
    return Fd
def hw(t, size=1.27): return 0.9 * size * len(t) + 1.0   # bold heading width estimate, generous
def hnotes(x, y_last, rows, size=1.27, pitch=2.0, align=False):
    """rows = [(heading or '', body)], bottom-up anchored: the last row's baseline is y_last. A row with an empty
    heading continues the body of the row above, aligned with it."""
    o = ''; n = len(rows)
    col = x + max(hw(h + ':', size) for h, b in rows if h) + 0.5 if align else x
    ys = [y_last - pitch * (n - 1 - i) for i in range(n)]
    for (h, b), y in zip(rows, ys):
        if h:
            o += text(h + ':', x, y, size=size, bold=True, just='left bottom')
            if not align: col = x + hw(h + ':', size)
        if b: o += text(b, col, y, size=size, italic=True, just='left bottom')
    return o

from gfx import rect, line
def table(x, y, widths, rows, size=0.9, row_h=3.3, pad=1.0, header=True):
    """grid table whose text clears every cell line by >= 0.6 mm (text extent ~1.8 x size incl. descenders)."""
    o = ''; W = sum(widths); H = row_h * len(rows)
    o += rect(x, y, x + W, y + H, width=0.15)
    for i in range(1, len(rows)): o += line(x, y + i * row_h, x + W, y + i * row_h, 0.25 if (header and i == 1) else 0.15)
    cx = x
    for w in widths[:-1]: cx += w; o += line(cx, y, cx, y + H, 0.15)
    base = row_h / 2 + 0.79 * size
    for i, r in enumerate(rows):
        cx = x
        for w, t in zip(widths, r):
            if t: o += text(t, cx + pad, y + i * row_h + base, size=size, bold=(header and i == 0), just='left bottom')
            cx += w
    return o, H

def vnotes(x, y_top, blocks, size=1.27, pitch=2.0, gap=0.6):
    """blocks = [(heading, [body lines])]: bold heading line then italic body lines, top-down from baseline y_top."""
    o = ''; y = y_top
    for h, body in blocks:
        o += text(h, x, y, size=size, bold=True, just='left bottom'); y += pitch
        for b in body: o += text(b, x, y, size=size, italic=True, just='left bottom'); y += pitch
        y += gap
    return o, y

def fpc_rows(netfile, ref):
    """{pin: signal} for a connector, from a KiCad s-expr netlist; unnamed nets name the far signal through its part."""
    import re
    s = open(netfile).read()
    nets = []
    body = s[s.index('(nets'):]
    for chunk in re.split(r'\(net\s*\(code', body)[1:]:
        name = re.search(r'\(name "([^"]*)"\)', chunk).group(1)
        nodes = re.findall(r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)', chunk)
        nets.append((name, nodes))
    bypin = {}; byref = {}
    for name, nodes in nets:
        for r, p in nodes: bypin[(r, p)] = name; byref.setdefault(r, []).append((p, name))
    out = {}
    for (r, p), name in bypin.items():
        if r != ref: continue
        if name.startswith('Net-('):
            far = [(rr, pp) for nm, nodes in nets if nm == name for rr, pp in nodes if rr != ref and not rr.startswith('U')]
            if far:
                rr, pp = far[0]; other = [n for q, n in byref[rr] if q != pp][0].split('/')[-1]
                name = '%s via %s' % (other, rr)
        out[p] = name.split('/')[-1] if ' via ' not in name else name
    return out
