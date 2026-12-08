"""F3 helpers for the T121 redraw scripts (halow, gps, esp32c5, antenna)."""
import sys, re, shutil, textwrap
from redraw import Redraw
from sed import frame, text, norm_fields, items, anchor

def start(sheet, page):
    dst = (sys.argv[1] if len(sys.argv) > 1 else 'f3') + '/' + sheet
    shutil.copy('../../hardware/kicad/' + sheet, dst)
    R = Redraw(dst, pwr_base=10000 + 500 * page)
    R.dst = dst
    # pins that carry a no-connect flag in the original drawing
    ncpts = {(round(p[0], 2), round(p[1], 2)) for a, b, k in items(R.t) if k == 'no_connect' for p in anchor(R.t[a:b], k)}
    R.ncpins = []
    for (ref, unit), d in R.sym.items():
        for q in R.lib[d['lib']]:
            if q['unit'] in (0, d['unit']):
                try:
                    pp = R.p(ref, q['num'], unit if len([k for k in R.sym if k[0] == ref]) > 1 else None)
                    if (round(pp[0], 2), round(pp[1], 2)) in ncpts: R.ncpins.append((ref, q['num']))
                except KeyError: pass
    return R

def old_texts(R):
    return [re.search(r'\(text "((?:\\.|[^"\\])*)"', R.t[a:b]).group(1).replace('\\n', '\n') for a, b, k in items(R.t) if k == 'text']

def wrap(t, n=95):
    out = []
    for para in t.split('\n'): out += textwrap.wrap(para, n)
    return out

def finish(R, F):
    for ref, num in R.ncpins: R.nc(ref, num)
    R.add(F)
    t = R.save()
    open(R.dst, 'w').write(norm_fields(t))
    print('saved', R.dst)

# ---------------- T121b helpers (notes blocks, link diagrams, icons); used only by the F3 scripts
import gfx
from sed import text as _text

def nblock(x, y, blocks, n=90, size=1.27, pitch=2.0):
    """structured notes at (x, y = first baseline): blocks = [(heading, [paragraphs])], paragraphs wrapped at n chars."""
    B = [(h, sum((textwrap.wrap(p, n) for p in L), [])) for h, L in blocks]
    return gfx.notes(x, y, B, size=size, pitch=pitch)

def link(x0, x1, y0, left, right, rows, bw=15.24, pitch=5.08, size=1.0):
    """two blocks joined by labelled arrows. rows = [(label, dir)], dir '>' (left to right), '<' or '<>'.
    Returns (text, bottom y)."""
    n = len(rows); h = pitch * (n + 1)
    o = gfx.box(x0, y0, x0 + bw, y0 + h, left, size=size) + gfx.box(x1 - bw, y0, x1, y0 + h, right, size=size)
    for i, (lab, d) in enumerate(rows):
        y = y0 + pitch * (i + 1); xa, xb = x0 + bw, x1 - bw
        if d == '>': o += gfx.arrow(xa, y, xb, y, head=1.0)
        elif d == '<': o += gfx.arrow(xb, y, xa, y, head=1.0)
        else: o += gfx.arrow(xa, y, xb, y, head=1.0, both=True)
        o += _text(lab, (xa + xb) / 2, y - 1.0, size=size, just='bottom')
    return o, y0 + h

def antenna(x, y, lines, size=1.0):
    """simple antenna glyph: mast from (x, y) up 6 mm with a V on top; caption lines centred below y."""
    o = gfx.line(x, y, x, y - 6) + gfx.poly([(x - 2, y - 8.5), (x, y - 6), (x + 2, y - 8.5)])
    for i, t in enumerate(lines): o += _text(t, x, y + 2.2 + i * 1.8, size=size, just='')
    return o
