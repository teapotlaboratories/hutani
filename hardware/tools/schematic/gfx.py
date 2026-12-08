"""T121b shared schematic graphics: one visual vocabulary for every sheet (KiCad 10 graphic items, default colour,
so they follow the theme). All sizes in mm. Text helpers come from sed.text.
Line widths: 0.15 thin (grids, axes ticks), 0.25 normal (boxes, arrows, curves), 0.5 frames (sed.frame).
Text sizes: 1.27 body, 1.0 small (axis ticks, table cells if tight), bold 1.27 for headings."""
import math
from sed import text, fmt, u

def poly(pts, width=0.25, dash=False, fill=False):
    P = ' '.join('(xy %s %s)' % (fmt(x), fmt(y)) for x, y in pts)
    return ('\t(polyline\n\t\t(pts\n\t\t\t%s\n\t\t)\n\t\t(stroke\n\t\t\t(width %s)\n\t\t\t(type %s)\n\t\t)\n\t\t(fill\n\t\t\t(type %s)\n\t\t)\n'
            '\t\t(uuid "%s")\n\t)\n') % (P, width, 'dash' if dash else 'default', 'outline' if fill else 'none', u())

def line(x0, y0, x1, y1, width=0.25, dash=False): return poly([(x0, y0), (x1, y1)], width, dash)

def arrow(x0, y0, x1, y1, width=0.25, head=1.0, both=False):
    """line with a filled head at (x1, y1) (and at the start if both)."""
    o = line(x0, y0, x1, y1, width)
    def hd(xa, ya, xb, yb):
        a = math.atan2(yb - ya, xb - xa); w = head * 0.45
        p1 = (xb - head * math.cos(a) + w * math.sin(a), yb - head * math.sin(a) - w * math.cos(a))
        p2 = (xb - head * math.cos(a) - w * math.sin(a), yb - head * math.sin(a) + w * math.cos(a))
        return poly([(xb, yb), p1, p2, (xb, yb)], width, fill=True)
    o += hd(x0, y0, x1, y1)
    if both: o += hd(x1, y1, x0, y0)
    return o

def path_arrow(pts, width=0.25, head=1.0):
    """orthogonal multi-segment arrow ending at pts[-1]."""
    o = poly(pts[:-1] + [pts[-1]], width) if len(pts) > 2 else ''
    a, b = pts[-2], pts[-1]
    return o + (arrow(a[0], a[1], b[0], b[1], width, head) if len(pts) > 2 else arrow(a[0], a[1], b[0], b[1], width, head))

def rect(x0, y0, x1, y1, width=0.25, dash=False):
    return ('\t(rectangle\n\t\t(start %s %s)\n\t\t(end %s %s)\n\t\t(stroke\n\t\t\t(width %s)\n\t\t\t(type %s)\n\t\t)\n'
            '\t\t(fill\n\t\t\t(type none)\n\t\t)\n\t\t(uuid "%s")\n\t)\n') % (fmt(x0), fmt(y0), fmt(x1), fmt(y1), width, 'dash' if dash else 'default', u())

def box(x0, y0, x1, y1, lines, size=1.27, bold_first=True, dash=False):
    """a labelled block: rectangle with centred text lines (str or list)."""
    L = [lines] if isinstance(lines, str) else lines
    o = rect(x0, y0, x1, y1, dash=dash)
    cy = (y0 + y1) / 2; n = len(L); pitch = size * 1.6
    for i, t in enumerate(L):
        y = cy + (i - (n - 1) / 2) * pitch
        o += text(t, (x0 + x1) / 2, y, size=size, bold=(bold_first and i == 0), just='')
    return o

def grid_table(x, y, widths, rows, row_h=2.54, size=1.0, header=True, vc=False):
    """table with cell borders; rows = list of lists of str; first row bold if header. vc=True centres the glyphs
    vertically in the cell (default keeps the old baseline). Returns (text, height)."""
    o = ''; W = sum(widths); H = row_h * len(rows)
    o += rect(x, y, x + W, y + H, width=0.15)
    for i in range(1, len(rows)): o += line(x, y + i * row_h, x + W, y + i * row_h, 0.15 if not (header and i == 1) else 0.25)
    cx = x
    for w in widths[:-1]: cx += w; o += line(cx, y, cx, y + H, 0.15)
    for i, r in enumerate(rows):
        cx = x
        for w, t in zip(widths, r):
            if t: o += text(t, cx + 0.8, y + i * row_h + ((row_h / 2 + 0.88 * size) if vc else (row_h + size) / 2), size=size, bold=(header and i == 0), just='left bottom')
            cx += w
    return o, H

def axes(x, y, w, h, xr, yr, xticks=(), yticks=(), xlabel='', ylabel='', size=1.0, xgap=0.9, ygap=0.9):
    """chart frame: origin bottom-left at (x, y + h). xr/yr = (min, max) data ranges. Returns (text, map) where
    map(dx, dy) -> sheet point."""
    def m(dx, dy): return (x + (dx - xr[0]) / (xr[1] - xr[0]) * w, y + h - (dy - yr[0]) / (yr[1] - yr[0]) * h)
    o = line(x, y + h, x + w, y + h, 0.15) + line(x, y, x, y + h, 0.15)
    for v, lab in xticks:
        px, py = m(v, yr[0]); o += line(px, py, px, py + 0.6, 0.15); o += text(lab, px, py + xgap + size, size=size, just='')
    for v, lab in yticks:
        px, py = m(xr[0], v); o += line(px - 0.6, py, px, py, 0.15); o += text(lab, px - ygap, py + size * 0.35, size=size, just='right bottom')
    if xlabel: o += text(xlabel, x + w, y + h + 2.2 + size, size=size, just='right bottom', italic=True)
    if ylabel: o += text(ylabel, x, y - 1.0, size=size, just='left bottom', italic=True)
    return o, m

def plot(m, pts, width=0.25, dash=False): return poly([m(a, b) for a, b in pts], width, dash)

def heading(t, x, y, size=1.27): return text(t, x, y, size=size, bold=True, just='left bottom')

def notes(x, y, blocks, size=1.27, pitch=2.0, width_chars=None):
    """structured note block: blocks = [(heading or None, [lines])]. Headings bold (e.g. 'Decision', 'Settings',
    'Check on board 1'), lines italic. Returns (text, height)."""
    o = ''; yy = y
    for hdr, L in blocks:
        if hdr: o += text(hdr, x, yy, size=size, bold=True, just='left bottom'); yy += pitch
        for t in L: o += text(t, x, yy, size=size, italic=True, just='left bottom'); yy += pitch
        yy += pitch * 0.4
    return o, yy - y
