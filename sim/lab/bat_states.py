"""Bat: share of people found when a person's echo is d dB weaker or stronger (child, side view, blanket...). Built on Owl's budget sums. Simulated echoes, calculated shift.
Usage: python sim/lab/bat_states.py <dir with G501.json G502.json>"""
import sys; sys.path.insert(0, "sim/lab")
import numpy as np, people_owl_budget as O
B, FL = O.load(); S, h, w = O.curve(B)
PO = ('standing', 'sitting', 'lying')
for name, kw in (("as simulated", {}), ("1 m + 8 receivers", dict(d=1.0, g=9.0))):
    print(name)
    DG = [O.dist_gain(b['v'], b['fl'], b['pos'], b['post'], kw['d']) if 'd' in kw else 1 for b in B]
    s = [(b['own'] * DG[i]).sum() * 10 ** (kw.get('g', 0) / 10) for i, b in enumerate(B)]
    for d in (3, 0, -3, -6, -9, -12, -17):
        print(f"  {d:+d} dB " + " ".join(f"{p} {np.mean([O.P(s[i] * 10 ** (d / 10), w) for i, b in enumerate(B) if b['post'] == p]):.2f}" for p in PO))
