"""nets touching the parts of one sheet: name -> pins (only this sheet's refs shown, others counted)"""
import sys, re; sys.path.insert(0, '.')
from netcmp import parse, F, v
from redraw import Redraw
R = Redraw(sys.argv[1]); refs = {k[0] for k in R.sym}
T = parse(open(sys.argv[2]).read())
for n in F(F(T, 'nets')[0], 'net'):
    nodes = [(v(x, 'ref'), v(x, 'pin')) for x in F(n, 'node')]
    mine = [f'{r}.{p}' for r, p in nodes if r in refs]
    if mine: print(v(n, 'name'), ':', ' '.join(sorted(mine)), '(+%d)' % (len(nodes) - len(mine)) if len(nodes) > len(mine) else '')
for k, d in sorted(R.sym.items()):
    print('PINS', k[0], d['lib'].split(':')[1], ' '.join('%s=%s' % (q['num'], q['name']) for q in R.lib[d['lib']] if q['unit'] in (0, d['unit'])))
