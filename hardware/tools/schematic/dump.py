import sys, re; sys.path.insert(0, '.'); from sed import *
s = open(sys.argv[1]).read(); import collections
c = collections.Counter(k for _, _, k in items(s)); print(dict(c))
for a, b, k in items(s):
    blk = s[a:b]
    if k == 'symbol':
        r = re.search(r'\(property "Reference" "([^"]+)"', blk).group(1); v = re.search(r'\(property "Value" "([^"]*)"', blk).group(1)
        if r.startswith('#') and len(sys.argv) < 3: continue
        print('S', r, v, anchor(blk, k)[0], re.search(r'\(at [-\d.]+ [-\d.]+ ([-\d.]+)', blk).group(1))
    elif k in ('hierarchical_label', 'label', 'global_label', 'text'):
        print(k[0].upper() + k[1:4], re.search(r'\(%s "([^"]*)"' % k, blk).group(1)[:60], anchor(blk, k))
print('bbox', bbox(s))
