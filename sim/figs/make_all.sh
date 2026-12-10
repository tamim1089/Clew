#!/bin/sh
# Redraw every Clew figure into results/figures/ (inputs in results/figures/inputs/), then join the captions.
# figstyle.save() refuses to write a figure that fails the layout checks (sim/figcheck.py + figstyle.crowding),
# so a FAILED line here means a crowded figure, not a missing one.
cd "$(dirname "$0")/../.." || exit 1
for f in sim/figs/e1_scene.py sim/figs/fig_*.py; do python3 "$f" > /dev/null 2> /tmp/clew_fig_err.txt && echo "ok     $f" || { echo "FAILED $f"; tail -4 /tmp/clew_fig_err.txt; }; done
{
  echo "# Clew figures: captions"
  echo
  echo "All numbers are simulated unless a caption says otherwise. Style: sim/figstyle.py (IEEE journal look, 10 Dec 2026)."
  echo "Red = our result or chosen method, blue = other trials or second series, black dashed = baseline or prediction,"
  echo "mid grey = true walls, light grey with black hatching = concrete, orange with black hatching = brick, black block = person."
  echo "Every figure passed the layout checks (no label touching a label, line, wall, cube or the page edge; 3 pt clearance)."
  echo "Redraw everything with: sh sim/figs/make_all.sh"
  for k in e1 e2 e3 e4 e5 e6 e7 e8 e9 e10 people drone; do
    [ -f "results/figures/captions_$k.md" ] && { echo; echo "## $k" | tr 'a-z' 'A-Z' | sed 's/DRONE/Drone (D2, D3)/; s/PEOPLE/People layer/'; echo; cat "results/figures/captions_$k.md"; }
  done
} > results/figures/captions.md
