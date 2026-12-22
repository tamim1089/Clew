"""Beaver: far scans -> wall pieces (Crane's two frozen far rules, one side at a time) -> beaver_join.py. SIMULATED.

  python sim/lab/beaver_far_pieces.py results/neon/raw_hollow_G502_west_far20_pole.npz [more sides of the same villa]

Writes things/far_<villa>_<A|B>.json (pieces) and ..._joined.json, and scores the join against the true walls (scoring only).
The control "walls cut" removes the true walls' own echoes before drawing, so every piece it gives is false. The house
outline W x D is taken from the simulation; in the field it has to come from the face echoes and the units' positions."""
import os, re, sys, json, time
sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
import crane_far_score as F                                      # Crane's frozen loader and rules, imported unchanged
import beaver_join as J

OUT = "docs/debate/agents/things"


def runs(M, u):
    """marks (u index, depth) -> lines (depth, from, to), grouped as lynx_assemble.py does"""
    got = []
    for k, p in sorted(M):
        for r in got:
            if 0 < k - r[-1][0] <= 2 and abs(p - r[-1][1]) <= 0.1:
                r.append((k, p)); break
        else:
            got.append([(k, p)])
    return [(float(np.median([p for _, p in r])), float(u[r[0][0]] - 0.05), float(u[r[-1][0]] + 0.05)) for r in got]


def main(files):
    villa = None; got = {("A", False): [], ("B", False): [], ("A", True): [], ("B", True): []}
    for path in files:
        villa, side, kind = re.search(r"raw_hollow_(\w+?)_(west|east|front|back)_far20_(\w+)\.npz", path).groups()
        t = int(os.path.getmtime(path))
        u, dv, deep, flip, A0, Az, z0, g = F.one(path, villa, side)
        walls = F.walls_of(villa, side)
        cut = np.zeros(A0.shape, bool)
        for q in walls:
            cut |= ((u > q["a"]) & (u < q["b"]))[:, None] & (np.abs(dv - q["at"]) <= 0.4)[None, :]
        none = np.full(A0.shape, -999.)
        for rule, maps in (("A", A0), ("B", Az)):
            for empty in (False, True):
                m = np.where(cut, -999., maps) if empty else maps
                Fw, Ea = (none, m) if flip else (m, none)
                lim, M = F.draw(rule, u, dv, Fw, Ea, [(0, deep), (g, deep)] if flip else [(g, deep), (0, deep)])
                for at, a, b in runs(M, u):
                    got[rule, empty].append(dict(k="wall", look=side, axis="y" if side in ("west", "east") else "x", at=round(at, 3), a=round(a, 2), b=round(b, 2), t=t))
                got[rule, empty].append(dict(k="looked", look=side, u0=float(u[0]), u1=float(u[-1]), depth=round(deep - 0.6, 2), t=t))
        print(f"{villa} {side} {kind}: done")
    q = J.truth(villa); W, D = q["W"], q["D"]
    true_rooms = J.mask(J.join(W, D, J.damaged(q, np.random.default_rng(0), 1.01, 1.01, 0, 0))["rooms"], W, D)
    for (rule, empty), pieces in got.items():
        allp = J.shell(W, D) + pieces
        res = J.join(W, D, allp, now=int(time.time()))
        name = f"far_{villa}_{rule}" + ("_cut" if empty else "")
        if not empty:
            json.dump(dict(W=W, D=D, now=int(time.time()), pieces=allp), open(f"{OUT}/{name}.json", "w"))
            json.dump(res, open(f"{OUT}/{name}_joined.json", "w"))
        M = J.mask(res["rooms"], W, D)
        found = sum(any((t_ & m).sum() / max((t_ | m).sum(), 1) >= 0.7 for m in M) for t_ in true_rooms)
        invented = sum(any(0.15 < (m & t_).sum() / t_.sum() < 0.85 for t_ in true_rooms) for m in M)
        line = f"rule {rule}{' WALLS CUT' if empty else '':10s}: {sum(p['b'] - p['a'] for p in pieces if p['k'] == 'wall'):5.1f} m of pieces | "
        line += f"rooms sure {sum(R['sure'] == 'sure' for R in res['rooms'])}, maybe {sum(R['sure'] == 'maybe' for R in res['rooms'])} | true rooms found {found} of {len(true_rooms)}, invented {invented}"
        for sure, label in ((True, "sure"), (False, "dashed")):
            tot, good = J.drawn_right(res["walls"], q["inner"], sure)
            line += f" | {label} walls {tot:4.1f} m, {good / tot:.0%} right" if tot else f" | {label} walls none"
        print(line)


if __name__ == "__main__":
    main(sys.argv[1:])
