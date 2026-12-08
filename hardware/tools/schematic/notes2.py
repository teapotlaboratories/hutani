"""T121b compact structured notes: lines of (heading, text) with an inline bold heading, italic text, one line each.
Shared by the F2 sheets (power, battery, radio_power, holdoff)."""
from sed import text
def hw(h, size): return 0.82 * size * (len(h) + 1) + 0.6
def notes(x, y, rows, size=1.27, pitch=2.2, col=None):
    """rows: [(heading or '', text)]; y = baseline of the first line. A row with heading '' continues the previous one
    (indented to the previous heading's text column, or to col if given). Returns (sch text, y after the last line)."""
    o = ''; fixed = col is not None; c = col if fixed else x
    for h, t in rows:
        if h:
            o += text(h + ':', x, y, size=size, bold=True, just='left bottom'); c = col if fixed else x + hw(h, size)
        if t: o += text(t, c, y, size=size, italic=True, just='left bottom')
        y += pitch
    return o, y
