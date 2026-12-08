"""T121 schematic tidy helpers: raw-text edits of a KiCad 10 .kicad_sch.
Items are the top-level s-expressions after lib_symbols. A region move shifts every item whose anchor lies in the
rectangle (symbols with their fields, labels, junctions, no-connects, texts, graphics); a wire moves when both ends are
inside, and a wire with one end inside is stretched (that end moves) and reported, so it can be re-bent orthogonally.
Frames are plantpal-style 0.5 mm rectangles in the default graphic colour with a bold 3 mm title in the bottom-right
corner and an optional one-line spec in 1.27 mm text above the title."""
import re, uuid
G = 1.27
def r2(v): return round(v / 0.01) * 0.01

def close(s, i):
    d = 0; q = False; j = i
    while j < len(s):
        c = s[j]
        if q:
            if c == '\\': j += 1
            elif c == '"': q = False
        elif c == '"': q = True
        elif c == '(': d += 1
        elif c == ')':
            d -= 1
            if d == 0: return j + 1
        j += 1
    raise ValueError('unbalanced')

def items(s):
    """(start, end, kind) of each child of the root (kicad_sch ...), found by paren depth (any indentation)."""
    i = s.index('(kicad_sch') + 1; out = []; q = False
    while i < len(s):
        c = s[i]
        if c == '(':
            e = close(s, i); k = re.match(r'\((\w+)', s[i:i + 40]).group(1)
            out.append((i, e, k)); i = e; continue
        if c == ')': break
        i += 1
    return out

NUM = r'(-?[\d.]+)'
def fmt(v):
    v = r2(v); t = ('%.4f' % v).rstrip('0').rstrip('.'); return '0' if t in ('-0', '') else t

def anchor(blk, kind):
    if kind == 'wire' or kind == 'polyline' or kind == 'bus':
        return [tuple(map(float, p)) for p in re.findall(r'\(xy ' + NUM + ' ' + NUM + r'\)', blk)]
    if kind == 'rectangle':
        a = re.search(r'\(start ' + NUM + ' ' + NUM, blk); b = re.search(r'\(end ' + NUM + ' ' + NUM, blk)
        return [(float(a.group(1)), float(a.group(2))), (float(b.group(1)), float(b.group(2)))]
    m = re.search(r'\(at ' + NUM + ' ' + NUM, blk)
    return [(float(m.group(1)), float(m.group(2)))] if m else []

def inside(p, R):
    x0, y0, x1, y1 = R; return x0 - 1e-6 <= p[0] <= x1 + 1e-6 and y0 - 1e-6 <= p[1] <= y1 + 1e-6

def shift_all(blk, dx, dy, pts=None):
    """shift every (at x y), (xy x y), (start x y), (end x y) in blk; if pts is given, only xy points in that set."""
    def at(m): return '(%s %s %s' % (m.group(1), fmt(float(m.group(2)) + dx), fmt(float(m.group(3)) + dy))
    if pts is None:
        return re.sub(r'\((at|xy|start|end) ' + NUM + ' ' + NUM, at, blk)
    def xy(m):
        p = (float(m.group(2)), float(m.group(3)))
        return at(m) if any(abs(p[0] - q[0]) < 1e-4 and abs(p[1] - q[1]) < 1e-4 for q in pts) else m.group(0)
    return re.sub(r'\((xy) ' + NUM + ' ' + NUM, xy, blk)

def move(s, R, dx, dy, skip=('sheet_instances', 'title_block', 'paper', 'uuid', 'generator', 'generator_version', 'version', 'embedded_fonts', 'lib_symbols'), log=None):
    """move everything anchored in R by (dx, dy). Returns (new text, stretched wires [(old a, old b, moved end)])."""
    out = []; last = 0; stretched = []; n = 0
    for a, b, k in items(s):
        if k in skip: continue
        blk = s[a:b]; P = anchor(blk, k)
        if not P: continue
        ins = [inside(p, R) for p in P]
        if k == 'wire' and any(ins) and not all(ins):
            mv = [p for p, i in zip(P, ins) if i]
            nb = shift_all(blk, dx, dy, mv); stretched.append((P[0], P[1], mv[0]))
        elif (k in ('wire', 'polyline', 'rectangle', 'bus') and all(ins)) or (k not in ('wire', 'polyline', 'rectangle', 'bus') and ins[0]):
            nb = shift_all(blk, dx, dy)
        else:
            continue
        out.append(s[last:a] + nb); last = b; n += 1
    out.append(s[last:])
    if log is not None: log.append((R, dx, dy, n, len(stretched)))
    return ''.join(out), stretched

def insert(s, txt):
    i = s.rindex('\n\t(sheet_instances') + 1 if '\n\t(sheet_instances' in s else s.rindex(')')
    return s[:i] + txt + s[i:]

def u(): return str(uuid.uuid4())

def rect(x0, y0, x1, y1, width=0.5, dash=False):
    return ('\t(rectangle\n\t\t(start %s %s)\n\t\t(end %s %s)\n\t\t(stroke\n\t\t\t(width %s)\n\t\t\t(type %s)\n\t\t)\n'
            '\t\t(fill\n\t\t\t(type none)\n\t\t)\n\t\t(uuid "%s")\n\t)\n') % (fmt(x0), fmt(y0), fmt(x1), fmt(y1), width, 'dash' if dash else 'default', u())

def text(t, x, y, size=1.27, bold=False, italic=False, just='left bottom', thick=None):
    t = t.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')
    f = '\t\t\t\t(size %s %s)\n' % (size, size)
    if thick: f += '\t\t\t\t(thickness %s)\n' % thick
    if bold: f += '\t\t\t\t(bold yes)\n'
    if italic: f += '\t\t\t\t(italic yes)\n'
    J = '\t\t\t(justify %s)\n' % just if just else ''
    return ('\t(text "%s"\n\t\t(exclude_from_sim no)\n\t\t(at %s %s 0)\n\t\t(effects\n\t\t\t(font\n%s\t\t\t)\n%s\t\t)\n\t\t(uuid "%s")\n\t)\n') % (
        t, fmt(x), fmt(y), f, J, u())

def frame(x0, y0, x1, y1, title, spec=None, size=3):
    """plantpal frame: 0.5 mm rectangle, bold title at the bottom-right inside corner, optional italic spec lines
    (str or list, last line on the title baseline) at the bottom-left."""
    o = rect(x0, y0, x1, y1)
    o += text(title, x1 - 2.54, y1 - 2.54, size=size, bold=True, thick=round(size * 0.2, 2), just='right bottom')
    if spec:
        L = [spec] if isinstance(spec, str) else spec
        for i, t in enumerate(reversed(L)):
            o += text(t, x0 + 2.54, y1 - 2.54 - 2.54 * i, size=1.27, italic=True, just='left bottom')
    return o

def table(x, y, rows, cols, size=1.27, dy=2.54):
    """rows of cells at column x offsets (cols), one text item per cell, left-aligned."""
    o = ''
    for i, r in enumerate(rows):
        for c, t in zip(cols, r):
            if t: o += text(t, x + c, y + i * dy, size=size, bold=(i == 0), just='left bottom')
    return o

def wire(a, b):
    return ('\t(wire\n\t\t(pts\n\t\t\t(xy %s %s) (xy %s %s)\n\t\t)\n\t\t(stroke\n\t\t\t(width 0)\n\t\t\t(type default)\n\t\t)\n\t\t(uuid "%s")\n\t)\n') % (
        fmt(a[0]), fmt(a[1]), fmt(b[0]), fmt(b[1]), u())

def strip(s, kinds):
    """remove top-level items of the given kinds (with their leading whitespace and trailing newline)."""
    out = []; last = 0
    for a, b, k in items(s):
        if k in kinds:
            a0 = a
            while a0 > 0 and s[a0 - 1] in ' \t': a0 -= 1
            out.append(s[last:a0]); last = b + 1 if s[b:b + 1] == '\n' else b
    out.append(s[last:]); return ''.join(out)

def bbox(s, kinds=None):
    xs = []; ys = []
    for a, b, k in items(s):
        if k in ('lib_symbols', 'title_block', 'sheet_instances'): continue
        if kinds and k not in kinds: continue
        for p in anchor(s[a:b], k): xs.append(p[0]); ys.append(p[1])
    return min(xs), min(ys), max(xs), max(ys)

GRAPH = ('wire', 'polyline', 'rectangle', 'bus')
def move_multi(s, plan, skip=('sheet_instances', 'title_block', 'paper', 'uuid', 'generator', 'generator_version', 'version', 'embedded_fonts', 'lib_symbols')):
    """plan = [(name, R, dx, dy)], first match wins, classified on the original text. A wire with ends in two plans is
    stretched: each end moves with its own plan. Returns (text, unassigned [(kind, pts)], stretched [(old pts, new pts)])."""
    def who(p):
        for n, R, dx, dy in plan:
            if inside(p, R): return (dx, dy)
        return None
    out = []; last = 0; un = []; st = []
    for a, b, k in items(s):
        if k in skip: continue
        blk = s[a:b]; P = anchor(blk, k)
        if not P: continue
        W = [who(p) for p in P]
        if k in GRAPH:
            if all(w is None for w in W): un.append((k, P)); continue
            if len(set(W)) == 1:
                nb = shift_all(blk, *W[0])
            else:
                nb = blk
                newp = []
                for p, w in zip(P, W):
                    d = w or (0, 0); newp.append((r2(p[0] + d[0]), r2(p[1] + d[1])))
                # rewrite point by point (xy order preserved)
                it = iter(newp)
                nb = re.sub(r'\(xy ' + NUM + ' ' + NUM, lambda m: '(xy %s %s' % tuple(map(fmt, next(it))), blk)
                if k == 'wire': st.append((P, newp))
        else:
            if W[0] is None: un.append((k, P)); continue
            nb = shift_all(blk, *W[0])
        out.append(s[last:a] + nb); last = b
    out.append(s[last:])
    return ''.join(out), un, st

def norm_fields(s, size=1.27):
    """Reference/Value of every real (non-#) symbol to one text size."""
    out = []; last = 0
    for a, b, k in items(s):
        if k != 'symbol': continue
        blk = s[a:b]
        if re.search(r'\(property "Reference" "#', blk): continue
        nb = re.sub(r'(\(property "(?:Reference|Value)" "[^"]*"\s*\(at [^)]*\).*?\(size )[\d.]+ [\d.]+', lambda m: m.group(1) + '%s %s' % (size, size), blk, flags=re.S)
        out.append(s[last:a] + nb); last = b
    out.append(s[last:]); return ''.join(out)

def set_field(s, ref, field, x=None, y=None, ang=None, just=None, dx=0, dy=0):
    """move one field of symbol ref (absolute x/y or relative dx/dy), optionally set its angle and justify."""
    for a, b, k in items(s):
        if k != 'symbol': continue
        blk = s[a:b]
        if not re.search(r'\(property "Reference" "%s"' % re.escape(ref), blk): continue
        m = re.search(r'\(property "%s" "[^"]*"\s*\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)' % field, blk, re.S)
        X = x if x is not None else float(m.group(1)) + dx; Y = y if y is not None else float(m.group(2)) + dy; A = ang if ang is not None else float(m.group(3))
        nb = blk[:m.start(1) - 4] + '(at %s %s %s)' % (fmt(X), fmt(Y), fmt(A)) + blk[m.end(3) + 1:]
        if just is not None:
            e = close(nb, m.start(1) - 4 - len(m.group(0)) + len(m.group(0)))  # unused
        if just is not None:
            pst = nb.index('(property "%s"' % field); pe = close(nb, pst); pb = nb[pst:pe]
            pb2 = re.sub(r'\s*\(justify[^)]*\)', '', pb)
            if just: pb2 = pb2.replace('(effects', '(effects (justify %s)' % just, 1) if '(effects' in pb2 else pb2
            nb = nb[:pst] + pb2 + nb[pe:]
        return s[:a] + nb + s[b:]
    raise KeyError(ref)
