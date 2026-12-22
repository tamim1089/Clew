"""Heron, P11.6.3: of the marks within 1 m of a person, how many have a radar-drawn wall between mark and person (G501 ground floor, saved runs, simulated)."""
import io, contextlib, numpy as np
with contextlib.redirect_stdout(io.StringIO()): exec(open("sim/lab/heron_deaf.py").read().split("# 1 echo model")[0]); import people_owl_ghost as G
for name, pat in (("echo runs", "echo/own_G501_*.jsonl"), ("sum runs", "sum/people_120_G501_*.jsonl")):
    for wn, W in (("radar-drawn walls", radar_walls("G501", 0)), ("true walls", true_walls("G501", 0))):
        n = x = 0
        for r in G.recs(pat):
            if r["floor"]: continue
            M = G.marks(r); used, pu = set(), set()
            for q, a, b in sorted((np.hypot(p[0] - m[0], p[1] - m[1]), a, b) for a, p in enumerate(r["people"]) for b, m in enumerate(M)):
                if q <= 1 and a not in pu and b not in used:
                    pu.add(a); used.add(b); n += 1; x += sum(crossed(W, r["people"][a], M[b][:2])) > 0
        print(f"{name}, {wn}: {x} of {n} matched marks are across a wall from the person")
