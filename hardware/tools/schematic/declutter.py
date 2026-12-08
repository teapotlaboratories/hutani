"""T121b: move Reference/Value fields (as a pair) until every text clears every stroke and text by GAP.
usage: python3 declutter.py <projdir> <sheet.kicad_sch> [gap=0.6] [rounds=4]
Geometry comes from KiCad's own SVG plot (clear.py); moves are written into the .kicad_sch property (at)."""
import sys, re, os, math, subprocess, glob, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clear
from sed import items, fmt, close
PD, SHEET = sys.argv[1], sys.argv[2]; GAP = float(sys.argv[3]) if len(sys.argv) > 3 else 0.6; ROUNDS = int(sys.argv[4]) if len(sys.argv) > 4 else 4
SVGD = os.path.join(PD, '.svg')

def export():
    shutil.rmtree(SVGD, ignore_errors=True); os.makedirs(SVGD)
    subprocess.run(['kicad-cli', 'sch', 'export', 'svg', '-o', SVGD, os.path.join(PD, 'linknode.kicad_sch')], capture_output=True)
    try: os.rmdir(os.path.expanduser('~/.local/share/kicad/10.0/scripting'))
    except OSError: pass
    root = open(os.path.join(PD, 'linknode.kicad_sch')).read()
    for m in re.finditer(r'\(property "Sheetname" "([^"]+)".*?\(property "Sheetfile" "([^"]+)"', root, re.S):
        if m.group(2) == SHEET: return os.path.join(SVGD, 'linknode-%s.svg' % m.group(1))
    return os.path.join(SVGD, 'linknode.svg')

def move_field(path, own, dx, dy):
    s = open(path).read()
    for a, b, k in items(s):
        if k != 'symbol': continue
        blk = s[a:b]
        if not re.search(r'\(property "Reference" "%s"' % re.escape(own['ref']), blk): continue
        m = re.search(r'\(property "%s" "[^"]*"\s*\(at ([-\d.]+) ([-\d.]+)' % own['f'], blk)
        if not m or abs(float(m.group(1)) - own['at'][0]) > 1e-3 or abs(float(m.group(2)) - own['at'][1]) > 1e-3: continue
        nb = blk[:m.start(1)] + fmt(float(m.group(1)) + dx) + ' ' + fmt(float(m.group(2)) + dy) + blk[m.end(2):]
        open(path, 'w').write(s[:a] + nb + s[b:]); return True
    return False

def clearance(bb, geo, texts, skip, kind='field', own=None):
    best = 99
    for g in geo:
        if g[0] == 'seg':
            if g[1][0] > bb[2] + 3 and g[2][0] > bb[2] + 3 or g[1][0] < bb[0] - 3 and g[2][0] < bb[0] - 3: continue
            if g[1][1] > bb[3] + 3 and g[2][1] > bb[3] + 3 or g[1][1] < bb[1] - 3 and g[2][1] < bb[1] - 3: continue
            d = clear.seg_box(g[1], g[2], bb) - g[4] / 2
        elif g[0] == 'circ': d = max(0, clear.box_box(bb, (g[1][0], g[1][1], g[1][0], g[1][1])) - g[2] - g[4] / 2)
        else: d = clear.box_box(bb, (g[1][0], g[1][1], g[2][0], g[2][1]))
        best = min(best, d)
    for u in texts:
        if id(u) in skip: continue
        best = min(best, clear.box_box(bb, u['bb']))
    return best

def run():
    path = os.path.join(PD, SHEET); log = []
    for rnd in range(ROUNDS):
        svg = export(); texts, geo = clear.parse_svg(svg); F = clear.sch_fields(path)
        bad = clear.check(svg, path)
        # re-run the classification to get subjects with owners
        TB = (177, 166, 286, 199)
        texts = [t for t in texts if t['bb'][1] > 12.5 and not (TB[0] <= t['bb'][0] and t['bb'][1] >= TB[1] - 1)]
        geo = [g for g in geo if not all(TB[0] <= p[0] <= TB[2] and TB[1] <= p[1] <= TB[3] for p in ([g[1], g[2]] if g[0] in ('seg', 'box') else [g[1]]))
               and not any(p[0] < 12.01 or p[0] > 284.99 or p[1] < 12.01 or p[1] > 197.99 for p in ([g[1], g[2]] if g[0] in ('seg', 'box') else [g[1]]))]
        owned = {}
        for t in texts:
            if t['col'] not in ('#006464', '#939390'): continue
            best = None
            for f in F:
                if f['s'] != t['s']: continue
                d = clear.box_box(t['bb'], (f['at'][0] - .1, f['at'][1] - .1, f['at'][0] + .1, f['at'][1] + .1))
                if d < 1.6 and (best is None or d < best[0]): best = (d, f)
            if best: t['own'] = best[1]; owned.setdefault((best[1]['ref'], best[1]['sym']), []).append(t)
        anchors = [(f['sym'], f['ref']) for f in F if not f['pw']]
        moved = 0
        for key, T in owned.items():
            ref, sym = key; pw = ref.startswith('#')
            def ggeo(t):
                if not pw: return geo
                return [g for g in geo if not all(abs(p[0] - sym[0]) <= 2.6 and abs(p[1] - sym[1]) <= 2.6 for p in ([g[1], g[2]] if g[0] in ('seg', 'box') else [g[1]]))]
            G = ggeo(None); skip = {id(t) for t in T}
            cur = min(clearance(t['bb'], G, texts, skip) for t in T)
            inner = 99 if len(T) < 2 else clear.box_box(T[0]['bb'], T[1]['bb'])
            if cur >= GAP and inner >= GAP: continue
            # fix the pair spacing first: push the lower text down
            if inner < GAP and len(T) == 2:
                lo, hi = sorted(T, key=lambda t: t['bb'][1])[::-1], None
                a, b = sorted(T, key=lambda t: t['bb'][1])
                if a['bb'][3] <= b['bb'][1] + 0.5:
                    d = GAP - (b['bb'][1] - a['bb'][3]) + 0.05
                    if move_field(path, b['own'], 0, d): b['own']['at'] = (b['own']['at'][0], b['own']['at'][1] + d); b['bb'] = (b['bb'][0], b['bb'][1] + d, b['bb'][2], b['bb'][3] + d)
            U = (min(t['bb'][0] for t in T), min(t['bb'][1] for t in T), max(t['bb'][2] for t in T), max(t['bb'][3] for t in T))
            cx, cy = (U[0] + U[2]) / 2, (U[1] + U[3]) / 2
            d_own0 = math.hypot(cx - sym[0], cy - sym[1])
            cands = []
            R = 6 if not pw else 3
            steps = [i * 0.5 for i in range(-int(R / 0.5), int(R / 0.5) + 1)]
            for dx in steps:
                for dy in steps:
                    nb = [(t['bb'][0] + dx, t['bb'][1] + dy, t['bb'][2] + dx, t['bb'][3] + dy) for t in T]
                    c = min(clearance(b, G, texts, skip) for b in nb)
                    ncx, ncy = cx + dx, cy + dy; d_own = math.hypot(ncx - sym[0], ncy - sym[1])
                    amb = 0
                    if not pw:
                        for (ax, ay), r2 in anchors:
                            if r2 != ref and math.hypot(ncx - ax, ncy - ay) < d_own - 0.5: amb = 1; break
                    cands.append((c >= GAP and not amb, -(d_own - d_own0 if d_own > d_own0 else 0) - 0.3 * math.hypot(dx, dy), c, dx, dy))
            ok = [k for k in cands if k[0]]
            pick = max(ok, key=lambda k: k[1]) if ok else max(cands, key=lambda k: (not k[0] and k[2]))
            if (pick[3], pick[4]) == (0, 0): continue
            for t in T:
                if move_field(path, t['own'], pick[3], pick[4]):
                    t['bb'] = (t['bb'][0] + pick[3], t['bb'][1] + pick[4], t['bb'][2] + pick[3], t['bb'][3] + pick[4])
                    t['own']['at'] = (t['own']['at'][0] + pick[3], t['own']['at'][1] + pick[4])
            moved += 1
        log.append((rnd, len(bad), moved))
        print('round', rnd, 'violations', len(bad), 'moved', moved, flush=True)
        if moved == 0: break
    svg = export(); bad = clear.check(svg, path)
    print('final violations', len(bad))
    for x in sorted(bad): print('   ', x)
    shutil.rmtree(SVGD, ignore_errors=True)
run()
