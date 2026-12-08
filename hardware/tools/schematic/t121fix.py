"""T121 helpers for the F1 sheets (new file; does not change redraw.py/sed.py behaviour)."""
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sed import items, close, fmt

def gnd_values(s):
    """Every power:GND at rotation 0: Value text centred just below the symbol (templates may carry a side offset)."""
    out = []; last = 0
    for a, b, k in items(s):
        if k != 'symbol': continue
        blk = s[a:b]
        if 'lib_id "power:GND"' not in blk: continue
        m = re.search(r'\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', blk)
        if float(m.group(3) or 0) != 0: continue
        x, y = float(m.group(1)), float(m.group(2))
        i = blk.index('(property "Value"'); e = close(blk, i); pb = blk[i:e]
        pb = re.sub(r'\(at [-\d.]+ [-\d.]+(?: [-\d.]+)?\)', '(at %s %s 0)' % (fmt(x), fmt(y + 3.81)), pb, count=1)
        pb = re.sub(r'\s*\(justify[^)]*\)', '', pb)
        out.append(s[last:a] + blk[:i] + pb + blk[e:]); last = b
    out.append(s[last:]); return ''.join(out)

def shift_unit_fields(s, ref, unit, dx, dy):
    """Move the Reference and Value fields of one unit of a multi-unit symbol by (dx, dy)."""
    out = []; last = 0
    for a, b, k in items(s):
        if k != 'symbol': continue
        blk = s[a:b]
        if not re.search(r'\(property "Reference" "%s"' % re.escape(ref), blk): continue
        if int((re.search(r'\(unit (\d+)\)', blk) or [0, 1])[1]) != unit: continue
        for name in ('Reference', 'Value'):
            i = blk.index('(property "%s"' % name); e = close(blk, i); pb = blk[i:e]
            pb = re.sub(r'\(at ([-\d.]+) ([-\d.]+)', lambda m: '(at %s %s' % (fmt(float(m.group(1)) + dx), fmt(float(m.group(2)) + dy)), pb, count=1)
            blk = blk[:i] + pb + blk[e:]
        out.append(s[last:a] + blk); last = b
    out.append(s[last:]); return ''.join(out)

import textwrap
def wrapnotes(blocks, chars):
    """[(heading, [paragraphs])] -> [(heading, [wrapped lines])] at about `chars` characters per line."""
    out = []
    for h, paras in blocks:
        L = []
        for p in paras:
            L += textwrap.wrap(p, chars, break_on_hyphens=False) or ['']
        out.append((h, L))
    return out

def fnotes(x, y, blocks, chars, size=1.27, pitch=2.0):
    """gfx.notes with wrapping. Returns (text, height)."""
    import gfx
    return gfx.notes(x, y, wrapnotes(blocks, chars), size=size, pitch=pitch)
