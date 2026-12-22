"""Facing walls for the side-wall step, taken from the radar's own dots and not from the villa file (gate L8).
Rule set on villas A and B only (2026-12-16): ground-floor runs along x from export_model.find_walls, deeper than 1 m, joined when
within JOIN m in depth; kept when the joined runs cover at least MINLEN m. The depth is the mean weighted by run length.
Usage: VILLA=G7 python sim/lab/radar_rows.py <dots.bin>   prints the rows string for duplex_map.py, then the check against the villa file."""
import os, sys, json
import numpy as np
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), *p) for p in (("..",), ("..", "..", "tools"), (".",))]
JOIN, MINLEN = float(os.environ.get("JOIN", "0.35")), float(os.environ.get("MINLEN", "2.0"))


def cover(runs):
    t, e = 0.0, -99.0
    for a, b in sorted(runs):
        t += max(0.0, b - max(a, e)); e = max(e, b)
    return t


def rows(D):
    import export_model as X
    w = [(x["start"][1], x["start"][0], x["end"][0]) for x in X.find_walls(D)[0] if x["axis"] == "x" and x["floor_index"] == 0 and x["start"][1] > 1.0]
    w = sorted((y, min(a, b), max(a, b)) for y, a, b in w); G = []
    for r in w:
        if G and r[0] - np.average([q[0] for q in G[-1]], weights=[q[2] - q[1] for q in G[-1]]) <= JOIN: G[-1].append(r)
        else: G.append([r])
    out = []
    for g in G:
        c = cover([q[1:] for q in g])
        if c >= MINLEN: out.append((round(float(np.average([q[0] for q in g], weights=[q[2] - q[1] for q in g])), 3), round(min(q[1] for q in g), 2), round(max(q[2] for q in g), 2), round(c, 2)))
    return out


def text(R):
    return ",".join(f"{y:g}" if b - a > 10.0 else f"{y:g}:{a:g}:{b:g}" for y, a, b, _ in R)


if __name__ == "__main__":
    import villa as V
    R = rows(np.fromfile(sys.argv[1], np.float32).reshape(-1, 5)); print(text(R))
    T = sorted((round(w["at"], 3), w["a"], w["b"]) for w in V.WALLS if w["axis"] == "x" and w["at"] > 0.5 and w["z"][0] <= 3.2 <= w["z"][1])
    hit = [min((abs(y - t[0]) for y, a, b, _ in R if min(b, t[2]) - max(a, t[1]) > 0.5), default=9.0) for t in T]
    bad = [r for r in R if not any(abs(r[0] - t[0]) < 0.15 and min(r[2], t[2]) - max(r[1], t[1]) > 0.5 for t in T)]
    print(json.dumps(dict(villa=os.environ.get("VILLA", "A"), true=T, found=sum(h < 0.15 for h in hit), of=len(T), worst_cm=round(100 * max([h for h in hit if h < 0.15], default=0), 1), false_rows=bad)))
