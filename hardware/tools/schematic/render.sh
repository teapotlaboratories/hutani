#!/bin/bash
# render.sh <proj dir> <outdir> [pages...]: PDF of the whole hierarchy, PNG per requested page (0 = root)
P=$1; O=$2; shift 2; mkdir -p $O
kicad-cli sch export pdf -o $O/all.pdf $P/linknode.kicad_sch >/dev/null 2>&1; rmdir ~/.local/share/kicad/10.0/scripting 2>/dev/null
for n in "$@"; do convert -density ${DPI:-110} "$O/all.pdf[$n]" -background white -alpha remove $O/p$n.png; done
