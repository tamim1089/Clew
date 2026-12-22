"""Face pairs (otter_pairs.py) with Crane's frozen practice-house limit (crane_factory.py, -32.5 dB against the outer wall at the same spot). Simulated.
Declared in docs/debate/agents/otter/real_yard.md. No arguments."""
import sys, os, tempfile, hashlib; sys.path[:0] = ["sim", "sim/lab"]
assert hashlib.sha256(open("sim/lab/crane_factory.py", "rb").read()).hexdigest()[:16] == "96e000a9690e75ec", "rule file changed"
import numpy as np, crane_factory as F, otter_pairs_core as P
C = P.C; u, v = P.u, P.v; T = tempfile.mkdtemp(); R = "results/neon/raw_hollow_G502_%s_d100_%s_fb40.npz"

def maps(s, src, mean):
    """(inside levels on v, outer wall level per column), raw dB from Crane's own focusing."""
    a = np.load(R % (s, src)); d = {n: a[n] for n in a.files}
    if mean:
        h = d["H_hollow"].astype(complex); tx, rx = d["tx"], d["rx"]; key = np.round(np.c_[rx - tx, tx[:, 1:], rx[:, 1:]], 2); g = np.unique(key, axis=0, return_inverse=True)[1].ravel()
        for q in np.unique(g): h[g == q] -= h[g == q].mean(0)
        d["H_hollow"] = h
    p = f"{T}/raw.npz"; np.savez(p, **d); _, x, dd, M, _ = F.ns["focus_side_fullband"](p, "G502", s); os.remove(p)
    col = lambda q, grid: np.interp(grid, dd, M[np.argmin(np.abs(x - q))], left=np.nan, right=np.nan)
    return np.array([col(q, 15. - v if s == "east" else v) for q in u]), np.array([col(q, np.arange(-.15, .25, .03)).max() for q in u])

def run(tag, A):
    on = {s: C.on_at(A[s], F.LIMIT) for s in A}; med = np.median(u); print(tag, "| marks per side:", {s: round(float(on[s].sum()) * .1, 1) for s in on})
    for name, lo, hi, m in P.CASES:
        o = P.pairs(on, lo, hi); s, w, dr, wf, hit = P.score(o, m)
        print(f"  {name:28s} shown {s:.2f} wrong {w:.2f} ({wf:.2f} doorways forgiven), {dr:.1f} m drawn")
        if m == 0 and abs(lo) < .4:
            for part, sel in (("first half", u < med), ("second half", u >= med)):
                W, at, has, hd = C.truth(P.WL); q = o & sel[:, None]; _, d2, w2, _ = C.count(q, P.WL)
                h = sum((np.abs(v[q[k]] - at[n]) <= .2).any() for n in range(len(W)) for k in np.flatnonzero(has[n] & sel)); print(f"    {part:12s} shown {h / (has & sel[None]).sum():.2f} wrong {w2 / max(d2, 1e-9):.2f}")

chk = F.load("G502", [R % (s, "noext") for s in ("west", "east")]); s, w, d = F.score(*chk[:2], chk[2], chk[3], F.LIMIT, u > -1)
print(f"CHECK Crane's own case, should read 0.75 / 0.19: shown {s:.2f} wrong {w:.2f}, {d:.1f} m")
filt = {s: maps(s, "none", True) for s in ("west", "east")}; raw = {s: maps(s, "none", False) for s in ("west", "east")}
for tag, ref in (("A: outer wall from the filtered map", filt), ("B: outer wall from the unfiltered map", raw)):
    run(tag, {s: np.nan_to_num(filt[s][0] - ref[s][1][:, None], nan=-999.) for s in filt})
