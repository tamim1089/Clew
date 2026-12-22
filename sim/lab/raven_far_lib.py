"""Raven: shared 20 m sums for the problem rows (calculated). Man at 20 m from the garden wall, house face 22.5 m, garden wall 1.96 m, wall copy depth = garden depth."""
import numpy as np, sys
C0 = 299792458.; LAM = C0 / 3.2e9; F = 22.49; R0 = 20.0; H = 1.96; GAPS = dict(front=1.82, west=2.49, east=2.08, back=3.54); L = lambda v: 10 * np.log10(v)
def J(v): return 0. if v <= -.78 else 6.9 + 20 * np.log10(np.hypot(v - .1, 1) + v - .1)
def over(ha, ht, d):  # two way knife edge loss over the garden wall to a point d m inside the face, height ht
    x = F + d; h = H - (ha + (ht - ha) * R0 / x); return 2 * J(h * np.sqrt(2 * x / (LAM * R0 * (x - R0))))
def seen_beyond(ha, ht):  # nearest depth inside at which a target of height ht is seen OVER the wall from height ha
    return (ha - ht) * R0 / (ha - H) - F if ha > H else None
FRES = np.sqrt(LAM * F / 2); SHARP = lambda walk, R=27.: LAM * R / (2 * walk)
PHASE_MM = 720 / (LAM * 1000)  # degrees per mm two way
def person_snr(eirp, lam, d=5., t=120.):  # claude_far_sums formula, person 0.3 m2 behind outer block
    R = F + d; p = eirp + 8 + 20 * np.log10(lam) + L(.3) - 30 * np.log10(4 * np.pi) - 40 * np.log10(R) - 25 - 5; return p - (-174 - L(t) + 10)
def behind(fb): return -20 * np.log10((F + 5) / F) - 2 * fb
def emit(rows):
    """write rows into items.md: only ids present in rows change; status, text starting '20 m:', evidence"""
    p = "docs/debate/agents/raven/items.md"; lines = open(p).read().split("\n"); n = 0
    for i, l in enumerate(lines):
        k = l.split(" | ")[0]
        if k in rows:
            s, text, ev = rows[k]; lines[i] = f"{k} | {s} | 20 m: {text} | {ev}"; n += 1; print(lines[i])
    open(p, "w").write("\n".join(lines)); print(f"{n} of {len(rows)} rows written", file=sys.stderr)
