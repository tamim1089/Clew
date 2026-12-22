"""Beaver: for Mole's wall / doorway / can't tell rule. Low-row dip at each true doorway, and how often plain wall of the
same side dips as much (windows 0.9 m wide, frozen contrast() and solid_windows() of things_score.py). SIMULATED.
Reads the low-row cache only. Villas G502 and G503 only (G504 low rows are Mole's one-shot test)."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import things_score as S

WIDTH, LIMITS = 0.9, (3, 6, 10)
for villa in sys.argv[1:2]:   # one villa per process: house_from_villa() caches the first villa it imports
    Hs = S.house_from_villa(villa)
    plain, doors = [], []
    for side in ("west", "east"):
        Z = np.load(os.path.join(S.OUT_DIR, "cache", f"{villa}_low_{side}_v1_base.npz"))
        ops = Hs["openings"].get(side, [])
        for w in S.walls_of(Hs, side):
            uw = Z[f"uw_{w['name']}"]; s = S.wall_strength(Z[f"w_{w['name']}"])
            plain += [c for c in (S.contrast(uw, s, a, b, w) for a, b in S.solid_windows(w, WIDTH, ops)) if c is not None]
            for d0, d1, state in w["doors"]:
                c = S.contrast(uw, s, d0, d1, w)
                if c is not None:
                    doors.append((state, side, w["name"], round(w["depth"], 1), round(d1 - d0, 2), round(float(c), 1)))
    plain = np.array(plain)
    print(f"{villa}: {len(plain)} plain 0.9 m places (overlapping, 0.1 m steps)")
    for t in LIMITS:
        hit = [d for d in doors if d[5] >= t]
        print(f"  dip of {t:2d} dB or more: plain wall {100 * np.mean(plain >= t):4.1f} %, open doorway views {sum(d[0] == 'open' for d in hit)} of {sum(d[0] == 'open' for d in doors)}, "
              f"shut {sum(d[0] == 'shut' for d in hit)} of {sum(d[0] == 'shut' for d in doors)}")
    for d in doors:
        print(f"    {d[0]:4s} {d[1]:4s} {d[2]:11s} {d[3]:5.1f} m deep, {d[4]:.2f} m wide: {d[5]:+5.1f} dB")
