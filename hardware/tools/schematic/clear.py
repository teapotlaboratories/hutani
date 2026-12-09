"""T121b text-clearance check from KiCad's own SVG plot (exact glyph strokes).
usage: python3 clear.py <svgdir> <projdir> [gap_mm=0.5] [sheet-substring] [-v]
Subjects: Reference/Value field text (matched to the .kicad_sch fields, multi-unit "Q1001A" included), local/hier
labels, notes and frame titles (every line, also against the other lines of its own block), pin numbers.
Obstacles: every non-text stroke (part bodies, pins, wires, junctions, no-connects, frames), other texts.
Exempt: a power symbol's value vs its own graphic; a label vs wires and its own shape; a pin number vs symbol
graphics, other pin numbers, pin names and a wire running parallel under it (KiCad's own pin-number offset).
Reports each subject closer than gap to any obstacle (stroke widths included)."""
import re, sys, glob, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sed import items
ARGS = [a for a in sys.argv[1:] if not a.startswith('-')]          # flags (-v) never count as positional arguments
GAP = float(ARGS[2]) if len(ARGS) > 2 else 0.5
ONLY = ARGS[3] if len(ARGS) > 3 and ARGS[3] else None

def parse_svg(p):
    s = open(p).read()
    tok = re.finditer(r'<g style="([^"]*)"|<g class="stroked-text"><desc>([^<]*)</desc>|</g>|<path((?:\s+style="[^"]*")?)\s*d="([^"]*)"|<circle cx="([-\d.]+)" cy="([-\d.]+)" r="([-\d.]+)"|<rect x="([-\d.]+)" y="([-\d.]+)" width="([-\d.]+)" height="([-\d.]+)"', s)
    stack = []; texts = []; geo = []; cur_text = None
    for m in tok:
        if m.group(1) is not None:
            st = re.search(r'stroke:(#[0-9A-Fa-f]{6})', m.group(1)); sw = re.search(r'stroke-width:([\d.]+)', m.group(1)); fl = re.search(r'fill:(#[0-9A-Fa-f]{6})', m.group(1))
            stack.append(('style', st.group(1) if st else None, float(sw.group(1)) if sw else 0, fl.group(1) if fl else None))
        elif m.group(2) is not None:
            stack.append(('text',)); cur_text = {'s': m.group(2).replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"'), 'pts': [], 'col': None, 'sw': 0}
            for e in reversed(stack):
                if e[0] == 'style': cur_text['col'] = e[1]; cur_text['sw'] = e[2]; break
        elif m.group(0) == '</g>':
            if stack:
                e = stack.pop()
                if e[0] == 'text' and cur_text: texts.append(cur_text); cur_text = None
        else:
            sty = next((e for e in reversed(stack) if e[0] == 'style'), ('style', None, 0, None))
            if m.group(4) is not None:
                P = [tuple(map(float, q)) for q in re.findall(r'([-\d.]+)[ ,]([-\d.]+)', m.group(4))]
                col, sw = sty[1], sty[2]
                if m.group(3):
                    st = re.search(r'stroke:(#[0-9A-Fa-f]{6})', m.group(3)); w = re.search(r'stroke-width:([\d.]+)', m.group(3))
                    if st: col = st.group(1)
                    if w: sw = float(w.group(1))
                if cur_text is not None: cur_text['pts'] += P
                else:
                    for a, b in zip(P, P[1:]): geo.append(('seg', a, b, col, sw))
            elif m.group(5) is not None:
                if cur_text is None: geo.append(('circ', (float(m.group(5)), float(m.group(6))), float(m.group(7)), sty[1], sty[2]))
            elif m.group(8) is not None:
                x, y, w, h = map(float, m.group(8, 9, 10, 11))
                if w > 290: continue
                if cur_text is None:
                    if sty[3] and sty[3] not in ('#F5F4EF',) and sty[1] is None:  # filled body
                        geo.append(('box', (x, y), (x + w, y + h), sty[3], 0))
                    else:
                        for a, b in (((x, y), (x + w, y)), ((x + w, y), (x + w, y + h)), ((x + w, y + h), (x, y + h)), ((x, y + h), (x, y))):
                            geo.append(('seg', a, b, sty[1], sty[2]))
    for t in texts:
        xs = [p[0] for p in t['pts']]; ys = [p[1] for p in t['pts']]; h = t['sw'] / 2
        t['bb'] = (min(xs) - h, min(ys) - h, max(xs) + h, max(ys) + h) if xs else None
    seen = set(); U = []
    for t in texts:
        if not t['bb']: continue
        k = (t['s'], tuple(round(v, 2) for v in t['bb']))
        if k in seen: continue
        seen.add(k); U.append(t)
    return U, geo

def seg_box(a, b, bb):
    """distance from segment ab to axis box bb (0 if they touch)."""
    x0, y0, x1, y1 = bb
    def inb(p): return x0 <= p[0] <= x1 and y0 <= p[1] <= y1
    if inb(a) or inb(b): return 0.0
    E = [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
    def inter(p, q, r, s):
        d = (q[0] - p[0]) * (s[1] - r[1]) - (q[1] - p[1]) * (s[0] - r[0])
        if abs(d) < 1e-12: return False
        t = ((r[0] - p[0]) * (s[1] - r[1]) - (r[1] - p[1]) * (s[0] - r[0])) / d; u = ((r[0] - p[0]) * (q[1] - p[1]) - (r[1] - p[1]) * (q[0] - p[0])) / d
        return 0 <= t <= 1 and 0 <= u <= 1
    if any(inter(a, b, r, s) for r, s in E): return 0.0
    def ps(p, r, s):
        dx, dy = s[0] - r[0], s[1] - r[1]; L = dx * dx + dy * dy
        t = 0 if L == 0 else max(0, min(1, ((p[0] - r[0]) * dx + (p[1] - r[1]) * dy) / L))
        return math.hypot(p[0] - r[0] - t * dx, p[1] - r[1] - t * dy)
    c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return min([ps(a, r, s) for r, s in E] + [ps(b, r, s) for r, s in E] + [ps(q, a, b) for q in c])

def box_box(a, b):
    dx = max(0, max(a[0], b[0]) - min(a[2], b[2])); dy = max(0, max(a[1], b[1]) - min(a[3], b[3])); return math.hypot(dx, dy)

def sch_fields(path):
    s = open(path).read(); F = []
    for a, b, k in items(s):
        if k != 'symbol': continue
        blk = s[a:b]; at = re.search(r'\(at ([-\d.]+) ([-\d.]+)', blk); sx, sy = float(at.group(1)), float(at.group(2))
        ref = re.search(r'\(property "Reference" "([^"]*)"', blk).group(1); pw = ref.startswith('#')
        for m in re.finditer(r'\(property "(Reference|Value)" "([^"]*)"\s*\(at ([-\d.]+) ([-\d.]+)', blk):
            F.append({'ref': ref, 'f': m.group(1), 's': m.group(2), 'at': (float(m.group(3)), float(m.group(4))), 'sym': (sx, sy), 'pw': pw})
    return F

def check(svg, sch):
    texts, geo = parse_svg(svg); F = sch_fields(sch)
    # page border + title block (drawn in #840000 beyond the drawing area): ignore geometry outside 12..285 / 12..198 or in the title block
    TB = (177, 166, 286, 199)
    def keep(g):
        pts = [g[1], g[2]] if g[0] in ('seg', 'box') else [g[1]]
        return not all(TB[0] <= p[0] <= TB[2] and TB[1] <= p[1] <= TB[3] for p in pts) and not any(p[0] < 12.01 or p[0] > 284.99 or p[1] < 12.01 or p[1] > 197.99 for p in pts)
    geo = [g for g in geo if keep(g)]
    texts = [t for t in texts if not (TB[0] <= t['bb'][0] and t['bb'][1] >= TB[1] - 1) and t['bb'][1] > 12.5]
    subj = []
    for t in texts:
        c = ((t['bb'][0] + t['bb'][2]) / 2, (t['bb'][1] + t['bb'][3]) / 2)
        if t['col'] in ('#006464', '#939390'):
            best = None
            for f in F:
                multi = f['f'] == 'Reference' and t['s'][:-1] == f['s'] and t['s'][-1:].isalpha()   # unit letter
                if f['s'] != t['s'] and not multi: continue
                d = box_box(t['bb'], (f['at'][0] - 0.1, f['at'][1] - 0.1, f['at'][0] + 0.1, f['at'][1] + 0.1))
                if d < 1.6 and (best is None or d < best[0]): best = (d, f)
            if best: t['kind'] = 'pwr' if best[1]['pw'] else 'field'; t['own'] = best[1]; subj.append(t)
        elif t['col'] in ('#0F0F0F', '#725600'): t['kind'] = 'label'; subj.append(t)
        elif t['col'] == '#0000C2': t['kind'] = 'note'; subj.append(t)
        elif t['col'] == '#A90000': t['kind'] = 'pinnum'; subj.append(t)
    out = []
    for t in subj:
        bb = t['bb']; worst = (99, None)
        for g in geo:
            if t['kind'] == 'label' and g[3] in ('#009600', '#725600', '#0F0F0F', None): continue
            if t['kind'] == 'pinnum':
                if g[3] in ('#840000', None) or g[0] == 'box': continue     # its own symbol body, body fill and pin line
                if g[0] == 'seg' and g[3] == '#009600':
                    wide = bb[2] - bb[0] >= bb[3] - bb[1] or len(t['s']) == 1
                    if (wide and abs(g[1][1] - g[2][1]) < 0.01) or (not wide and abs(g[1][0] - g[2][0]) < 0.01):
                        if seg_box(g[1], g[2], bb) - g[4] / 2 >= 0.3: continue   # wire on the pin line, under the number
            if t['kind'] == 'pwr':
                sx, sy = t['own']['sym']
                pts = [g[1], g[2]] if g[0] in ('seg', 'box') else [g[1]]
                if all(abs(p[0] - sx) <= 2.6 and abs(p[1] - sy) <= 2.6 for p in pts): continue
            if g[0] == 'seg': d = seg_box(g[1], g[2], bb) - g[4] / 2
            elif g[0] == 'circ': d = max(0, box_box(bb, (g[1][0], g[1][1], g[1][0], g[1][1])) - g[2] - g[4] / 2)
            else: d = box_box(bb, (g[1][0], g[1][1], g[2][0], g[2][1]))
            if d < worst[0]: worst = (d, g)
        for u in texts:
            if u is t: continue
            if t['kind'] == 'pinnum' and (u.get('col') == '#A90000' or (u.get('col') == '#006464' and u not in subj)): continue
            d = box_box(bb, u['bb'])
            if d < worst[0]: worst = (d, ('text', u['s']))
        if worst[0] < GAP:
            g = worst[1]; what = ('text "%s"' % g[1]) if g[0] == 'text' else ('%s %s' % (g[0], g[3]))
            out.append((round(worst[0], 2), t['kind'], t['s'][:40], (round(bb[0], 1), round(bb[1], 1)), what))
    return out

if __name__ == '__main__':
    sd, pd = sys.argv[1], sys.argv[2]
    name = {}
    import json
    root = open(pd + '/' + os.environ.get('PROJ', 'linknode') + '.kicad_sch').read()
    for m in re.finditer(r'\(property "Sheetname" "([^"]+)".*?\(property "Sheetfile" "([^"]+)"', root, re.S): name[m.group(1)] = m.group(2)
    tot = 0
    for svg in sorted(glob.glob(sd + '/*.svg')):
        base = os.path.basename(svg)[len(os.environ.get('PROJ', 'linknode')):-4].lstrip('-')
        sch = pd + '/' + (name[base] if base else os.environ.get('PROJ', 'linknode') + '.kicad_sch')
        if ONLY and ONLY not in sch: continue
        r = check(svg, sch); tot += len(r)
        print('%-28s %3d' % (os.path.basename(sch), len(r)))
        if ONLY or '-v' in sys.argv:
            for x in sorted(r): print('   ', x)
    print('total', tot)
