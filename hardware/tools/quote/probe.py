"""T103: PCBWay assembly calculator probes for cost-down options. Replays the saved T102 SMT turnkey request
(scratch/t102/pcbway_raw.json: full default form, no email field) with one or two fields changed. Board numbers only.
Usage: python3 probe.py out.json"""
import json, sys, time, urllib.request, urllib.parse
raw = json.load(open(''+__import__('os').path.join(__import__('os').path.dirname(__file__),'pcbway_raw.json')+''))
base = [r for r in raw['requests'] if r['label'] == 'smt turnkey qty10'][0]['payload']
assert not any('mail' in k.lower() for k, v in base)
URL = raw['endpoint']
def q(changes):
    p = [(k, changes.get(k, v)) for k, v in base]
    data = urllib.parse.urlencode(p).encode()
    rq = urllib.request.Request(URL, data=data, headers={'User-Agent': 'Mozilla/5.0', 'X-Requested-With': 'XMLHttpRequest',
         'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8', 'Referer': 'https://www.pcbway.com/quotesmt.aspx'})
    r = json.loads(urllib.request.urlopen(rq, timeout=30).read())
    row = r[0]; time.sleep(1.5)
    return {'price': float(row['Price']), 'days': row['Data'], 'tiers': dict(zip(row.get('ListQty') or [], [row.get(f'Price{i}') for i in ('', '1', '2', '3')]))}
B = {'boardType': '1', 'hidAssemblySide': '5', 'txtICType': '90', 'txtPadsNum': '295', 'txtBGA': '9', 'txtHolesNum': '3', 'partVias': '1'}
cases = [('baseline both sides', {}), ('top side only', {'hidAssemblySide': '3'}),
         ('unique 75', {'txtICType': '75'}), ('unique 60', {'txtICType': '60'}),
         ('top side + unique 75', {'hidAssemblySide': '3', 'txtICType': '75'}),
         ('SMD parts 250', {'txtPadsNum': '250'}), ('panelized', {'boardType': '2'}),
         ('no THT (0)', {'txtHolesNum': '0'})]
out = {'date': time.strftime('%Y-%m-%dT%H:%M:%S%z'), 'endpoint': URL, 'base': B, 'results': {}}
for name, ch in cases:
    for n in ('10', '100'):
        c = dict(B); c.update(ch); c['txtBoardNum'] = n
        try: res = q(c)
        except Exception as e: res = {'error': str(e)}
        out['results'][f'{name} | qty {n}'] = res; print(name, n, res.get('price', res))
json.dump(out, open(sys.argv[1], 'w'), indent=1)
