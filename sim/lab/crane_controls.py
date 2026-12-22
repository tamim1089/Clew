"""Cheating checks and end errors for the P1 wall score (G502 east+west, 1.0 m, yard removed). Simulated, same villa as tuned on.
Marks and threshold rule as claude_p1_score4.py. Run: ... crane_controls.py [seeds|ends|cheat]"""
import os, sys, importlib
os.environ.setdefault("TAG", "d100_noext_fb40"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, claude_p1_score4 as S, neon_hood_reconstruct as H
from scipy.ndimage import maximum_filter1d
u = np.arange(.5, S.Dp - .5, .1); v = np.arange(.6, 15. - .6, .03); near = S.near; Dp = S.Dp; WL = list(S.WL)
def marks_A(seed=42, sides=("west", "east")):
    B = []
    for s in sides:
        _, x, d, M, _ = H.focus_side_fullband(f"results/neon/raw_hollow_G502_{s}_{os.environ['TAG']}.npz", "G502", s, seed=seed)
        A = np.array([np.interp(15. - v if s == "east" else v, d, M[np.argmin(np.abs(x - q))], left=np.nan, right=np.nan) for q in u]); B.append(A - np.nanmedian(A))
    return np.nan_to_num(np.fmax(*B) if len(B) > 1 else B[0], nan=-999.)
def on_at(A, T):
    pk = (A == maximum_filter1d(A, 17, axis=1)) & (A > -900); on = pk & (A > T); band = maximum_filter1d(on.astype(np.uint8), 5, axis=1); keep = np.zeros_like(on)
    for j in range(on.shape[1]):
        k = np.flatnonzero(band[:, j])
        for g in np.split(k, np.flatnonzero(np.diff(k) > 2) + 1):
            if len(g) >= 8: keep[g, j] = True
    return on & keep
def truth(walls):
    W = [w for w in walls if w["axis"] == "y"]; at = np.array([w["at"] for w in W])
    has = np.array([(u > w["a"]) & (u < w["b"]) & ~near(u, w["doors"], 0) for w in W]); hd = np.array([(u > w["a"]) & (u < w["b"]) & near(u, w["doors"], .3) for w in W]); return W, at, has, hd
def count(on, walls, forgive=False):
    W, at, has, hd = truth(walls); i, j = np.nonzero(on)
    if not len(i): return 0., 0., 0., 0.
    e = np.where(has[:, i].T, np.abs(at[None] - v[j][:, None]), 9.); ed = np.where(hd[:, i].T, np.abs(at[None] - v[j][:, None]), 9.).min(1) <= .35
    wr = (e.min(1) > .3) & ~(ed & forgive)
    hit = sum(sum((np.abs(v[j][i == k] - at[n]) <= .2).any() for k in np.flatnonzero(has[n])) for n in range(len(W)))
    return hit * .1, len(i) * .1, wr.sum() * .1, has.sum() * .1
def best(A, walls, wl=.2, forgive=False):
    b = (0., None, 0., 0.)
    for T in np.arange(3, 60, .5):
        h, d, w, tot = count(on_at(A, T), walls, forgive)
        if d >= 1 and w <= wl * d and h / tot > b[0]: b = (h / tot, T, d, w)
    return b
def plan(v_):
    os.environ.update(HARD="1", VILLA=v_, SIDE="west"); import villa as V; importlib.reload(V)
    return [w for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in"]
if __name__ == "__main__":
    what = sys.argv[1]
    if what == "seeds":
        for s in (1, 2, 3, 4, 5):
            A = marks_A(s); print(f"noise seed {s}: shown at 0.20 wrong {best(A, WL)[0]:.2f}, at 0.01 {best(A, WL, .01)[0]:.2f}, at 0.01 doorways forgiven {best(A, WL, .01, True)[0]:.2f}", flush=True)
    else:
        A = marks_A(); sh, T, drawn, wrong = best(A, WL); on = on_at(A, T); W, at, has, hd = truth(WL); i, j = np.nonzero(on)
        print(f"main: shown {sh:.2f} at {wrong/drawn:.2f} wrong, limit {T}, {drawn:.1f} m drawn, {wrong:.1f} m wrong, {has.sum()*.1:.1f} m of wall")
    if what == "ends":
        for n, w in enumerate(W):
            us = u[has[n]]; got = np.array([(np.abs(v[on[k]] - at[n]) <= .2).any() for k in np.flatnonzero(has[n])], bool)
            over = [u[k] for k in range(len(u)) if not (w["a"] < u[k] < w["b"]) and (np.abs(v[on[k]] - at[n]) <= .2).any()]
            seg = int((np.diff(np.r_[0, got.astype(int)]) == 1).sum()) if len(got) else 0
            first = us[got][0] - us[0] if got.any() else np.nan; last = us[-1] - us[got][-1] if got.any() else np.nan
            print(f"{w['name']:12s} depth {at[n]:5.2f} m from west, a..b {w['a']:.2f}..{w['b']:.2f}: {len(us)*.1:.1f} m, shown {got.sum()*.1:.1f} m in {seg} pieces, short at start {first:.1f} end {last:.1f} m, run past ends {len(over)*.1:.1f} m")
        ev = np.where(has[:, i].T, np.abs(at[None] - v[j][:, None]), 9.).min(1); wr = ev > .3
        dbl = sum(1 for k in range(len(u)) for a_, b_ in zip(v[on[k]][:-1], v[on[k]][1:]) if .2 < b_ - a_ <= .5)
        dep = {}
        for q in np.round(v[j][wr] * 5) / 5: dep[float(round(q, 1))] = dep.get(float(round(q, 1)), 0) + .1
        print("places with two marks 0.2 to 0.5 m apart:", dbl, "| marks outside the walk/outline 0.5 m: none scored | wrong marks by depth from west (m: metres):", {k: round(x, 1) for k, x in sorted(dep.items())})
        print(f"longest line along the walk: {max((len(g) for jj in range(on.shape[1]) for g in np.split(np.flatnonzero(on[:, jj]), np.flatnonzero(np.diff(np.flatnonzero(on[:, jj])) > 1) + 1)), default=0)*.1:.1f} m of {len(u)*.1:.1f}")
        for s in ("west", "east"):
            a1 = marks_A(sides=(s,)); print(f"{s} side alone: shown {best(a1, WL)[0]:.2f} at 0.20 wrong, doorways forgiven {best(a1, WL, .2, True)[0]:.2f}")
    if what == "cheat":
        M = WL
        for name, ws in (("walls moved 2.5 m", [dict(w, at=w["at"] + 2.5) for w in M]), ("plan of G503", plan("G503")), ("plan of G504", plan("G504")), ("plan of G505", plan("G505"))):
            h, d, w, tot = count(on, ws); print(f"{name:20s}: same marks score shown {h/tot:.2f}, wrong {w/d:.2f}")
        for s in (1, 2, 3):
            o2 = on[np.random.default_rng(s).permutation(len(u))]; h, d, w, tot = count(o2, M); print(f"places shuffled {s}    : shown {h/tot:.2f}, wrong {w/d:.2f}")
        h, d, w, tot = count(on, M, True); print(f"doorways forgiven   : wrong {w/d:.2f}")
        for name, ws in (("long walls (>3 m)", [w for w in M if w['b'] - w['a'] > 3]), ("short walls", [w for w in M if w['b'] - w['a'] <= 3]), ("within 4 m of a walk", [w for w in M if min(w['at'], 15 - w['at']) <= 4]), ("deeper than 4 m", [w for w in M if min(w['at'], 15 - w['at']) > 4])):
            if any(w["axis"] == "y" for w in ws): h, d, _, tot = count(on, ws); print(f"{name:20s}: shown {h/tot:.2f} of {tot:.1f} m")
        _, _, has2, _ = truth(M); per = [(W[n]['name'], np.mean([(np.abs(v[on[k]] - at[n]) <= .2).any() for k in np.flatnonzero(has[n])])) for n in range(len(W)) if has[n].any()]
        print("by wall:", {n: round(float(x), 2) for n, x in per}, "| walls with over half shown:", sum(x > .5 for _, x in per), "of", len(per))
        # no radar: draw full lines where other villas most often have a wall (G503 to G505), and lines at the garden wall copy depths
        P = sum(((np.abs(v[None, :] - t[1][:, None]) <= .1)[:, None, :] & t[2][:, :, None]).any(0).astype(float) for t in (truth(plan(q)) for q in ("G503", "G504", "G505"))) / 3
        for thr in (.3, .6, .9):
            o2 = np.zeros_like(on)
            for k in range(len(u)):
                c = np.flatnonzero(P[k] >= thr)
                if len(c): o2[k, [int(np.mean(g)) for g in np.split(c, np.flatnonzero(np.diff(c) > 1) + 1)]] = True
            if o2.any(): h, d, w, tot = count(o2, M); print(f"no radar, average plan of 3 villas over {thr}: shown {h/tot:.2f}, wrong {w/d:.2f}")
        for name, ds_ in (("garden wall copy depths 2.49 and 15-2.08", (2.49, 15 - 2.08)), ("fixed lines every 2.5 m", tuple(np.arange(2.5, 13, 2.5)))):
            o2 = np.zeros_like(on)
            for q in ds_: o2[:, np.argmin(np.abs(v - q))] = True
            h, d, w, tot = count(o2, M); print(f"{name}: shown {h/tot:.2f}, wrong {w/d:.2f}")
