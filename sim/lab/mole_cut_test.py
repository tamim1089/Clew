"""Mole: THE FROZEN CUT RULE and its test. Frozen 2026-12-22 about 22:55, before any G504 low-row file and any front or back low-row file of G503 was home.
Along each line claude_wall_rule.py draws from rows 2.0/2.3 m, per 0.1 m: drop = how far (low rows minus high rows) falls under the line's own solid parts.
  drop >= 6 dB: doorway (line removed)    4 to 6 dB: can't tell (dashed)    under 4 dB: wall. Low rows: 0.5 0.8 1.2 1.5 m.
Test: G504 walls seen from west and east (y). Second, if its front and back low files come: G503 walls running left to right (x). Each once.
DEAD if less than 30 % of the doorway metres are removed, or more than 20 % of wall metres are, or the doorway share is under twice the wall share.
  python mole_cut_test.py G504 y      (after: mole_cut.py solve G504 y, rerun until done)"""
import sys, hashlib
sys.path[:0] = ["sim", "sim/lab"]
import mole_cut as M

h, ax = sys.argv[1:3]
rows = M.call(h, ax, "low4", 6, 4)
c = M.table(rows)
tot = {t: sum(c[t, k] for k in ("wall", "can't tell", "doorway")) for t in ("door", "wall", "none")}
drawn = sum(tot.values())
kept = {t: c[t, "wall"] for t in tot}
ds, ws = c["door", "doorway"] / max(tot["door"], 1e-9), c["wall", "doorway"] / max(tot["wall"], 1e-9)
print(f"{h} {ax}: drawn by the high rows {drawn:.1f} m = {tot['wall']:.1f} wall, {tot['door']:.1f} doorway, {tot['none']:.1f} nothing; wrong {(tot['door'] + tot['none']) / drawn:.2f}")
print(f"  removed: {c['door', 'doorway']:.1f} m doorway ({ds:.0%}), {c['wall', 'doorway']:.1f} m wall ({ws:.0%}), {c['none', 'doorway']:.1f} m nothing")
print(f"  can't tell: {c['door', 'can' + chr(39) + 't tell']:.1f} m doorway, {c['wall', 'can' + chr(39) + 't tell']:.1f} m wall")
k = sum(kept.values())
print(f"  solid line after: {k:.1f} m, wrong {(kept['door'] + kept['none']) / max(k, 1e-9):.2f}")
print("  VERDICT:", "DEAD" if ds < 0.3 or ws > 0.2 or ds < 2 * ws else "holds")
