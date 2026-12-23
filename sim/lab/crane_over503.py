"""G503 added to the two-sides union, crane_over.py's functions unchanged. Frozen rule C. A look at a seen house. Simulated.
  python sim/lab/crane_over503.py [house]"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import crane_over as O
h = sys.argv[1] if len(sys.argv) > 1 else "G503"; Q = {s: O.load(h, s) for s in ("front", "back")}; S = [(q, O.lines(q)) for q in Q.values()]
for s, q in Q.items():
    t, mh, ms = O.F.colour(f"results/neon/raw_hollow_{h}_{s}_far20_pole_back10_over.npz")
    print(f"{h} {s}: type read {q['type']}, margin {abs(mh - ms):.2f} dB (hollow {mh:.2f}, solid {ms:.2f}), limit {q['lim']:.1f} dB, face {q['law']:+.1f} dB{'' if q['heard'] else ' NOT HEARD'}")
for n, x in (("street alone", S[:1]), ("back alone", S[1:]), ("BOTH", S)): print(f"  {n:13s} {O.fmt(x)}")
a, m, g, u = O.union(S), O.union(S, shift=1.), O.union(S, ("ground",)), O.union(S, ("up",))
sh, wr, mv = a[0] / a[1], a[2] / max(a[3], 1), m[0] / max(m[1], 1)
print(f"marks: shown {sh:.3f} (0.30), wrong {wr:.3f} (0.30), moved 1 m {mv:.3f} (under 0.05): {'MET' if sh >= .3 and wr <= .3 and mv < .05 else 'NOT MET'}")
