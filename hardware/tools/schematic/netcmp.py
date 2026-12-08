"""Compare two kicadsexpr netlists: same nets (name + ref/pin set) and same components (ref, value, footprint, LCSC). Usage: netcmp.py a.net b.net"""
import sys, re
def parse(s):
    toks = re.findall(r'\(|\)|"(?:\\.|[^"\\])*"|[^\s()]+', s); st = [[]]
    for t in toks:
        if t == '(': st.append([])
        elif t == ')': x = st.pop(); st[-1].append(x)
        else: st[-1].append(t[1:-1] if t.startswith('"') else t)
    return st[0][0]
F = lambda n, k: [c for c in n if isinstance(c, list) and c and c[0] == k]
v = lambda n, k: (F(n, k) or [[None, None]])[0][1]
def load(p):
    T = parse(open(p).read()); nets = {}; comps = {}
    for n in F(F(T, 'nets')[0], 'net'):
        nets[v(n, 'name')] = frozenset((v(x, 'ref'), v(x, 'pin')) for x in F(n, 'node'))
    for c in F(F(T, 'components')[0], 'comp'):
        lc = [f[2] for f in F(F(c, 'fields')[0], 'field') if len(f) > 2 and v(f, 'name') == 'LCSC'] if F(c, 'fields') else []
        comps[v(c, 'ref')] = (v(c, 'value'), v(c, 'footprint'), lc[0] if lc else None, tuple(sorted(x[1] for x in F(c, 'property') if len(x) > 1 and isinstance(x[1], list) and x[1][1] in ('dnp', 'exclude_from_bom'))) if False else None)
    return nets, comps
if __name__ == "__main__":
  (a, ca), (b, cb) = load(sys.argv[1]), load(sys.argv[2])
  bad = 0
  for n in sorted(set(a) | set(b)):
      if a.get(n) != b.get(n):
          bad += 1; print('NET', n, 'a-b', sorted((a.get(n) or set()) - (b.get(n) or set()))[:6], 'b-a', sorted((b.get(n) or set()) - (a.get(n) or set()))[:6])
  for r in sorted(set(ca) | set(cb)):
      if ca.get(r) != cb.get(r): bad += 1; print('COMP', r, ca.get(r), cb.get(r))
  print('nets', len(a), len(b), 'comps', len(ca), len(cb), 'MATCH' if not bad else 'DIFF %d' % bad)
