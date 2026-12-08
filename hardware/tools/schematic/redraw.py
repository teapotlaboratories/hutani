"""T121 redraw: re-place the parts of an existing sheet and rebuild its wiring, keeping every symbol block (UUIDs,
properties, instances) so the netlist and the board link do not change.
  R = Redraw('proj/x.kicad_sch')          # loads; pin positions come from the sheet's own lib_symbols
  R.place('U2', x, y, rot=None, mirror=None)   # fields move with the symbol (rotation change: fields keep offsets)
  R.p('U2', '29')  -> (x, y) of pin 29 at the new placement
  R.w(a, b, ...)   polyline; points are (x, y) or 'REF.PIN'
  R.pwr('GND', x, y, rot=0)   new power symbol cloned from a template on the sheet (value = net)
  R.label(kind, name, x, y, rot) moves the existing label of that name (kind 'hierarchical_label' / 'label')
  R.nc('U2', '30')  no-connect flag on a pin
  R.text(...) / R.frame(...) raw items from sed.py
  R.save(path)     strips old wires, junctions, no-connects, power symbols, texts and graphics; writes the new ones
Old power symbols are dropped and new ones numbered #PWR<base>+n (unique per sheet base)."""
import re, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sed import items, close, anchor, fmt, u, r2, rect, text, frame, table, norm_fields

def parse(s):
    toks = re.findall(r'\(|\)|"(?:\\.|[^"\\])*"|[^\s()]+', s); st = [[]]
    for t in toks:
        if t == '(': st.append([])
        elif t == ')': x = st.pop(); st[-1].append(x)
        else: st[-1].append(t[1:-1] if t.startswith('"') else t)
    return st[0][0]
F = lambda n, k: [c for c in n if isinstance(c, list) and c and c[0] == k]

class Redraw:
    def __init__(s, path, pwr_base=None):
        s.path = path; s.t = open(path).read()
        a = s.t.index('(lib_symbols'); b = close(s.t, a); L = parse(s.t[a:b])
        s.lib = {}
        for sym in F(L, 'symbol'):
            pins = []
            for sub in F(sym, 'symbol'):
                m = re.search(r'_(\d+)_(\d+)$', sub[1]); unit = int(m.group(1))
                for p in F(sub, 'pin'):
                    at = F(p, 'at')[0]; pins.append(dict(unit=unit, num=F(p, 'number')[0][1], name=F(p, 'name')[0][1], x=float(at[1]), y=float(at[2]), a=float(at[3]) if len(at) > 3 else 0.0))
            s.lib[sym[1]] = pins
        s.sym = {}; s.pwr_tmpl = {}; s.labels = {}; s.other = []
        for a, b, k in items(s.t):
            blk = s.t[a:b]
            if k == 'symbol':
                ref = re.search(r'\(property "Reference" "([^"]+)"', blk).group(1)
                lid = re.search(r'\(lib_id "([^"]+)"', blk).group(1)
                m = re.search(r'\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', blk)
                mir = re.search(r'\(mirror (\w)\)', blk[:blk.index('(property')])
                unit = int((re.search(r'\(unit (\d+)\)', blk) or [0, 1])[1])
                d = dict(ref=ref, lib=lid, x=float(m.group(1)), y=float(m.group(2)), rot=float(m.group(3) or 0), mir=mir.group(1) if mir else None, unit=unit, blk=blk)
                if ref.startswith('#'):
                    val = re.search(r'\(property "Value" "([^"]*)"', blk).group(1)
                    s.pwr_tmpl.setdefault(val, blk)
                else:
                    s.sym[(ref, unit)] = d
            elif k in ('hierarchical_label', 'label', 'global_label'):
                name = re.search(r'\(%s "([^"]*)"' % k, blk).group(1)
                s.labels.setdefault((k, name), []).append(blk)
        s.new = dict(); s.wires = []; s.pw = []; s.ncs = []; s.lab = {}; s.extra = ''
        nums = [int(x) for x in re.findall(r'\(property "Reference" "#(?:PWR|FLG)(\d+)"', s.t)]
        s.base = pwr_base if pwr_base is not None else (min(nums) if nums else 9000)

    def key(s, ref):
        ks = [k for k in s.sym if k[0] == ref]
        if len(ks) != 1: raise KeyError('%s units %s' % (ref, ks))
        return ks[0]
    def place(s, ref, x, y, rot=None, mirror=False, unit=None):
        k = (ref, unit) if unit else s.key(ref); d = s.sym[k]
        s.new[k] = dict(x=r2(x), y=r2(y), rot=d['rot'] if rot is None else rot, mir=d['mir'] if mirror is False else mirror)
    def cur(s, k):
        d = s.sym[k]; n = s.new.get(k, {}); return n.get('x', d['x']), n.get('y', d['y']), n.get('rot', d['rot']), n.get('mir', d['mir'])
    def p(s, ref, num, unit=None):
        k = (ref, unit) if unit else s.key(ref); d = s.sym[k]; x, y, rot, mir = s.cur(k)
        pin = [q for q in s.lib[d['lib']] if q['num'] == num and q['unit'] in (0, d['unit'])]
        if not pin: raise KeyError('%s.%s' % (ref, num))
        q = pin[0]; r = math.radians(rot)
        rx = q['x'] * math.cos(r) - q['y'] * math.sin(r); ry = q['x'] * math.sin(r) + q['y'] * math.cos(r)
        if mir == 'y': rx = -rx
        if mir == 'x': ry = -ry
        return (r2(x + rx), r2(y - ry))
    def pt(s, v):
        if isinstance(v, str):
            ref, num = v.rsplit('.', 1); return s.p(ref, num)
        return (r2(v[0]), r2(v[1]))
    def w(s, *pts):
        P = [s.pt(v) for v in pts]
        for a, b in zip(P, P[1:]):
            if a != b:
                if a[0] != b[0] and a[1] != b[1]: raise ValueError('diagonal wire %s %s' % (a, b))
                s.wires.append((a, b))
    def pwr(s, net, x, y, rot=0):
        if net not in s.pwr_tmpl: raise KeyError('no power template for ' + net)
        s.pw.append((net, s.pt((x, y)), rot))
    def nc(s, ref, num): s.ncs.append(s.p(ref, num))
    def label(s, kind, name, x, y, rot=None, i=0):
        s.lab[(kind, name, i)] = (s.pt((x, y)), rot)
    def add(s, txt): s.extra += txt
    def fld(s, ref, mode='right', dx=0, dy=0, unit=None):
        """Reference/Value placement in sheet coords, centred text, upright. mode: right/left (stacked beside),
        above/below (one line 'REF VALUE'), top/bottom (stacked above/below), hide (value hidden is not supported)."""
        s.fields = getattr(s, 'fields', {}); s.fields[ref] = (mode, dx, dy, unit)
    @staticmethod
    def tw(t): return 1.1 * len(t)
    def field_pos(s, ref):
        mode, dx, dy, unit = s.fields[ref]
        k = (ref, unit) if unit else s.key(ref); d = s.sym[k]; x, y, rot, mir = s.cur(k); x += dx; y += dy
        blk = d['blk']; rt = ref; vt = re.search(r'\(property "Value" "([^"]*)"', blk).group(1)
        wr, wv = s.tw(rt), s.tw(vt)
        if mode == 'right': return (x + 2.8 + wr / 2, y - 0.635), (x + 2.8 + wv / 2, y + 1.905)
        if mode == 'left': return (x - 2.8 - wr / 2, y - 0.635), (x - 2.8 - wv / 2, y + 1.905)
        if mode in ('above', 'below'):
            yy = y - 2.0 if mode == 'above' else y + 2.6
            tot = wr + 1.2 + wv; st = x - tot / 2
            return (st + wr / 2, yy), (st + wr + 1.2 + wv / 2, yy)
        if mode == 'rc': return (x + 2.8 + wr / 2, y - 1.05), (x + 2.8 + wv / 2, y + 1.05)
        if mode == 'lc': return (x - 2.8 - wr / 2, y - 1.05), (x - 2.8 - wv / 2, y + 1.05)
        if mode == 'top': return (x, y - 5.08), (x, y - 2.54)
        if mode == 'bottom': return (x, y + 2.54), (x, y + 5.08)
        raise ValueError(mode)

    def save(s, path=None):
        t = s.t
        # 1. move symbols
        out = []; last = 0
        for a, b, k in items(t):
            if k not in ('symbol', 'wire', 'junction', 'no_connect', 'text', 'rectangle', 'polyline', 'hierarchical_label', 'label', 'global_label'): continue
            blk = t[a:b]; nb = blk
            if k == 'symbol':
                ref = re.search(r'\(property "Reference" "([^"]+)"', blk).group(1)
                if ref.startswith('#'): nb = None
                else:
                    unit = int((re.search(r'\(unit (\d+)\)', blk) or [0, 1])[1]); kk = (ref, unit)
                    if kk in s.new:
                        d = s.sym[kk]; n = s.new[kk]; dx, dy = n['x'] - d['x'], n['y'] - d['y']
                        head = blk[:blk.index('(property')]
                        head2 = re.sub(r'\(at [-\d.]+ [-\d.]+(?: [-\d.]+)?\)', '(at %s %s %s)' % (fmt(n['x']), fmt(n['y']), fmt(n['rot'])), head, count=1)
                        head2 = re.sub(r'\s*\(mirror \w\)', '', head2)
                        if n['mir']: head2 = head2.replace('(unit', '(mirror %s)\n\t\t(unit' % n['mir'], 1)
                        body = blk[len(head):]
                        body = re.sub(r'(\(property "[^"]*" "[^"]*"\s*)\(at ([-\d.]+) ([-\d.]+)( [-\d.]+)?\)', lambda m: '%s(at %s %s%s)' % (m.group(1), fmt(float(m.group(2)) + dx), fmt(float(m.group(3)) + dy), m.group(4) or ''), body)
                        nb = head2 + body
                    if ref in getattr(s, 'fields', {}):
                        (rx, ry), (vx, vy) = s.field_pos(ref)
                        n = s.new.get(kk); rotn = n['rot'] if n else s.sym[kk]['rot']
                        ang = 90 if int(rotn) in (90, 270) else 0
                        def setp(nb, name, X, Y):
                            pst = nb.index('(property "%s"' % name); pe = close(nb, pst); pb = nb[pst:pe]
                            pb = re.sub(r'\(at [-\d.]+ [-\d.]+( [-\d.]+)?\)', '(at %s %s %s)' % (fmt(X), fmt(Y), ang), pb, count=1)
                            pb = re.sub(r'\s*\(justify[^)]*\)', '', pb)
                            return nb[:pst] + pb + nb[pe:]
                        nb = setp(nb, 'Reference', rx, ry); nb = setp(nb, 'Value', vx, vy)
            elif k in ('hierarchical_label', 'label', 'global_label'):
                name = re.search(r'\(%s "([^"]*)"' % k, blk).group(1)
                i = s.labels[(k, name)].index(blk) if blk in s.labels[(k, name)] else 0
                if (k, name, i) in s.lab:
                    (x, y), rot = s.lab[(k, name, i)]
                    m = re.search(r'\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)', blk)
                    r0 = float(m.group(3)); rr = r0 if rot is None else rot
                    nb = blk[:m.start()] + '(at %s %s %s)' % (fmt(x), fmt(y), fmt(rr)) + blk[m.end():]
                    if rot is not None and rot != r0:
                        just = {0: 'left', 180: 'right', 90: 'left', 270: 'right'}[int(rot)]
                        nb = re.sub(r'\(justify (left|right)', '(justify ' + just, nb)
            else:
                nb = None
            a0 = a
            while a0 > 0 and t[a0 - 1] in ' \t': a0 -= 1
            if nb is None:
                out.append(t[last:a0]); last = b + 1 if t[b:b + 1] == '\n' else b
            else:
                out.append(t[last:a] + nb); last = b
        out.append(t[last:]); t = ''.join(out)
        # 2. new items
        add = ''
        pinpts = []
        for k in s.sym:
            d = s.sym[k]
            for q in s.lib[d['lib']]:
                if q['unit'] in (0, d['unit']): pinpts.append(s.p(k[0], q['num'], k[1] if len([kk for kk in s.sym if kk[0] == k[0]]) > 1 else None))
        pinpts += [p for _, p, _ in s.pw]
        for (k, name, i), ((x, y), rot) in s.lab.items(): pinpts.append((x, y))
        # split every wire at pins, labels, power pins and other wire ends lying on its interior
        cut = set(pinpts) | {p for g in s.wires for p in g}
        segs = []
        for a, b in s.wires:
            on = sorted([c for c in cut if c not in (a, b) and ((a[0] == b[0] == c[0] and min(a[1], b[1]) < c[1] < max(a[1], b[1])) or (a[1] == b[1] == c[1] and min(a[0], b[0]) < c[0] < max(a[0], b[0])))],
                        key=lambda c: abs(c[0] - a[0]) + abs(c[1] - a[1]))
            pts = [a] + on + [b]
            segs += [(p1, p2) for p1, p2 in zip(pts, pts[1:])]
        for a, b in segs:
            add += '\t(wire\n\t\t(pts\n\t\t\t(xy %s %s) (xy %s %s)\n\t\t)\n\t\t(stroke\n\t\t\t(width 0)\n\t\t\t(type default)\n\t\t)\n\t\t(uuid "%s")\n\t)\n' % (fmt(a[0]), fmt(a[1]), fmt(b[0]), fmt(b[1]), u())
        for J in s.junctions(segs, pinpts):
            add += '\t(junction\n\t\t(at %s %s)\n\t\t(diameter 0)\n\t\t(color 0 0 0 0)\n\t\t(uuid "%s")\n\t)\n' % (fmt(J[0]), fmt(J[1]), u())
        for x, y in s.ncs:
            add += '\t(no_connect\n\t\t(at %s %s)\n\t\t(uuid "%s")\n\t)\n' % (fmt(x), fmt(y), u())
        for i, (net, (x, y), rot) in enumerate(s.pw, 1):
            blk = s.pwr_tmpl[net]
            ref = '#%s%d' % ('FLG' if 'PWR_FLAG' in blk else 'PWR', s.base + i)
            m = re.search(r'\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', blk); x0, y0 = float(m.group(1)), float(m.group(2)); r0 = float(m.group(3) or 0)
            nb = re.sub(r'\(at ([-\d.]+) ([-\d.]+)( [-\d.]+)?\)', lambda mm: '(at %s %s%s)' % (fmt(float(mm.group(1)) - x0 + x), fmt(float(mm.group(2)) - y0 + y), mm.group(3) or ''), blk)
            # symbol rotation; field text kept upright and re-centred for GND-type (below) / supply (above)
            nb = re.sub(r'^(\(symbol.*?\(at [-\d.]+ [-\d.]+) [-\d.]+\)', lambda mm: mm.group(1) + ' %s)' % fmt(rot), nb, count=1, flags=re.S)
            if rot != r0:
                below = 'GND' in net
                off = {0: (0, 4.17 if below else -4.17), 180: (0, -4.17 if below else 4.17)}.get(int(rot), (0, 0))
                if 'PWR_FLAG' in blk: off = {0: (0, -3.81), 180: (0, 3.81)}.get(int(rot), (0, 0))
                def fixval(mm):
                    pb = mm.group(0)
                    side = {(False, 90): (-3.81, 'left'), (False, 270): (3.81, 'left'), (True, 90): (3.05, 'right'), (True, 270): (-3.05, 'right')}.get((below, int(rot)))
                    if side:
                        pb = re.sub(r'\(at [-\d.]+ [-\d.]+( [-\d.]+)?\)', '(at %s %s 90)' % (fmt(x + side[0]), fmt(y)), pb, count=1)
                        pb = re.sub(r'\s*\(justify[^)]*\)', '', pb)
                        return pb.replace('(effects', '(effects (justify %s)' % side[1], 1)
                    pb = re.sub(r'\(at [-\d.]+ [-\d.]+( [-\d.]+)?\)', '(at %s %s 0)' % (fmt(x + off[0]), fmt(y + off[1])), pb, count=1)
                    return re.sub(r'\s*\(justify[^)]*\)', '', pb)
                pst = nb.index('(property "Value"'); pe = close(nb, pst)
                nb = nb[:pst] + fixval(re.match(r'.*', nb[pst:pe], re.S)) + nb[pe:]
            nb = re.sub(r'\(uuid "[^"]+"\)', lambda mm: '(uuid "%s")' % u(), nb, count=1)
            nb = re.sub(r'\(property "Reference" "#[A-Z]+\d+"', '(property "Reference" "%s"' % ref, nb)
            nb = re.sub(r'\(reference "#[A-Z]+\d+"\)', '(reference "%s")' % ref, nb)
            # pin uuids
            nb = re.sub(r'(\(pin "[^"]*"\s*\(uuid )"[^"]+"', lambda mm: mm.group(1) + '"%s"' % u(), nb)
            add += '\t' + nb + '\n'
        for (k, name, i), ((x, y), rot) in s.lab.items():
            if i < len(s.labels.get((k, name), [])): continue
            blk = s.labels[(k, name)][0]
            m = re.search(r'\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)', blk); rr = float(m.group(3)) if rot is None else rot
            nb = blk[:m.start()] + '(at %s %s %s)' % (fmt(x), fmt(y), fmt(rr)) + blk[m.end():]
            just = {0: 'left', 180: 'right', 90: 'left', 270: 'right'}[int(rr)]
            nb = re.sub(r'\(justify (left|right)', '(justify ' + just, nb)
            nb = re.sub(r'\(uuid "[^"]+"\)', lambda mm: '(uuid "%s")' % u(), nb)
            add += '\t' + nb + '\n'
        add += s.extra
        i = t.rindex('(sheet_instances'); i = t.rindex('\n', 0, i) + 1
        t = t[:i] + add + t[i:]
        open(path or s.path, 'w').write(t)
        return t

    @staticmethod
    def junctions(sg, pins):
        def on(pt, sgm):
            (x1, y1), (x2, y2) = sgm; x, y = pt
            return (x1 == x2 == x and min(y1, y2) < y < max(y1, y2)) or (y1 == y2 == y and min(x1, x2) < x < max(x1, x2))
        cnt = {}
        for a, b in sg:
            cnt[a] = cnt.get(a, 0) + 1; cnt[b] = cnt.get(b, 0) + 1
        pinset = set(pins)
        J = []
        for p, n in cnt.items():
            m = n + (1 if p in pinset else 0) + 2 * sum(1 for g in sg if on(p, g))
            if m >= 3: J.append(p)
        return sorted(set(J))

    def check(s):
        """wires that pass over a pin mid-segment (would connect it) and wire ends that land on nothing."""
        pins = {}
        for k, d in s.sym.items():
            for q in s.lib[d['lib']]:
                if q['unit'] in (0, d['unit']):
                    pins[s.p(k[0], q['num'], k[1] if len([kk for kk in s.sym if kk[0] == k[0]]) > 1 else None)] = '%s.%s' % (k[0], q['num'])
        bad = []
        for a, b in s.wires:
            for pp, name in pins.items():
                if pp not in (a, b) and Redraw.junctions([(a, b)], []) == [] and ((a[0] == b[0] == pp[0] and min(a[1], b[1]) < pp[1] < max(a[1], b[1])) or (a[1] == b[1] == pp[1] and min(a[0], b[0]) < pp[0] < max(a[0], b[0]))):
                    bad.append(('wire over pin', name, a, b))
        return bad
