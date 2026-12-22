"""Upstairs wall score, G502. Simulated. Written 2026-12-22 before any upstairs scan file exists; its hash is in
docs/debate/agents/upstairs/upstairs_score.sha256 and in the team chat.
Rule: claude_wall_rule.draw, unchanged (hash checked): 7 dB under the house's own loudest inner echoes (75th percentile over
the lanes, never under -46 dB), lines drawn 15 cm nearer the side they were heard from.
Maps: the same steps as proof_edge_rule.sides (crane_factory focusing, west and east, minus the outer wall's echo in the same
lane), fed with the upstairs files. One difference, chosen now: the focusing blanks the lanes at outer-wall doors. Both such
doors of G502 are on the ground floor, so the upstairs maps are not blanked there. The blanked result is printed too.
Scored: low rows 4.0/4.3 m and high rows 5.9/6.2 m, each on its own. The maximum of the two is printed as an extra.
Truth: upper inner walls seen head-on from west and east (grp in, axis y, floor at 3.5 m), doors cut out.
Lines, as claude's: ALIVE at 0.50 shown or more, 0.30 wrong or less, and walls moved 1.0 and 2.5 m under half the score.
Ground control: ground-floor walls where no upper wall stands within 0.5 m in that lane (G502: mostly the wall 13.37 m from
the west). Share of their metres with a line within 0.2 m, next to the same for that wall moved 1.0 m each way (chance).
PASS if under half the share of upper walls shown. Checked before the freeze with a ground scan scored as if it were
upstairs (--control): 0.91 of ground-only wall drawn, FAIL, as it must; it still scored 0.16 on the upper walls, because some
walls stand at the same place on both floors. So an upstairs result near 0.16 means nothing.
Prediction (21:01, my image model at its best limit, not this rule): low rows 0.55 shown, high rows 0.20.
  tools/slot.sh .venv/bin/python sim/lab/upstairs_score.py --ground   pipeline check: must give claude's 0.74 / 0.13 on G502
  tools/slot.sh .venv/bin/python sim/lab/upstairs_score.py --control  the ground control on a ground scan: must FAIL
  tools/slot.sh .venv/bin/python sim/lab/upstairs_score.py            once, when the four upstairs files are in results/neon"""
import sys, os, inspect, hashlib, importlib
os.environ.update(HARD="1", VILLA="G502", SIDE="west")
sys.path[:0] = ["sim", "sim/lab"]
assert hashlib.sha256(open("sim/lab/claude_wall_rule.py", "rb").read()).hexdigest()[:16] == "93b795336bb97c44", "the frozen rule changed"
import numpy as np, claude_wall_rule as R, proof_edge_rule as E, crane_factory as F, neon_hood_reconstruct as H

RES = "results/neon"
ROWS = dict(low=("up_low_noext", [4.0, 4.3]), high=("up_high_noext", [5.9, 6.2]))


def focusing(blank_doors):
    if blank_doors:
        return F.ns["focus_side_fullband"]                       # exactly what the ground rule used
    src = inspect.getsource(H.focus_side_fullband)
    for a, b in (("ds = np.arange(0.45, L_depth - 0.55, DG)", "ds = np.arange(-0.21, L_depth - 0.55, DG)"),
                 ("- cos_th)\n", "- cos_th) * (Dj[None, :] > 0)\n"), (' & ~near(xc, o.get("doors", []), 0.3)', "")):
        assert src.count(a) == 1, a
        src = src.replace(a, b)
    ns = dict(H.__dict__)
    exec(src, ns)
    return ns["focus_side_fullband"]


def sides(files, focus):
    """proof_edge_rule.sides, with the files and the focusing passed in"""
    out = []
    for side in ("west", "east"):
        V, x, d, M, _ = focus(files[side], "G502", side)
        u = np.arange(.5, V.OUT["depth"] - .5, .1); v = np.arange(.6, 15. - .6, .03)
        col = lambda p, grid: np.interp(grid, d, M[np.argmin(np.abs(x - p))], left=np.nan, right=np.nan)
        wall = np.array([col(p, np.arange(-.15, .25, .03)).max() for p in u])
        out.append(np.array([col(p, 15. - v if side == "east" else v) for p in u]) - wall[:, None])
    return u, v, [np.nan_to_num(a, nan=-999.) for a in out]


def walls(floor):
    os.environ.update(HARD="1", VILLA="G502", SIDE="west")
    import villa as V
    importlib.reload(V)
    pick = (lambda z: z > 3) if floor == "up" else (lambda z: z < .1)
    return [w for w in V.WALLS if w.get("grp") == "in" and w["axis"] == "y" and pick(w["z"][0])]


def lanes(u, W, cut_doors=True):
    return np.array([(u > w["a"]) & (u < w["b"]) & ~(E.C.near(u, w["doors"], 0) if cut_doors else np.zeros(len(u), bool)) for w in W])


def ground_control(u, M, up, ground):
    got = {}
    for k, p in M:
        got.setdefault(k, []).append(p)
    hu = lanes(u, up, cut_doors=False)
    hg = lanes(u, ground)
    only = np.array([hg[n] & ~np.any([hu[m] & (abs(up[m]["at"] - g["at"]) <= .5) for m in range(len(up))], 0) for n, g in enumerate(ground)])
    tot = only.sum()
    def share(shift):
        return sum(any(abs(p - (g["at"] + shift)) <= .2 for p in got.get(k, [])) for n, g in enumerate(ground) for k in np.flatnonzero(only[n])) / max(tot, 1)
    borrowed = [any(hg[n, k] and abs(p - g["at"]) <= .2 for n, g in enumerate(ground)) and not any(hu[m, k] and abs(p - up[m]["at"]) <= .3 for m in range(len(up))) for k, p in M]
    return share(0.), (share(-1.) + share(1.)) / 2, tot * .1, float(np.mean(borrowed)) if M else 0.


def report(name, u, v, Aw, Ae, W, ground=None):
    lim, M = R.draw(u, v, Aw, Ae)
    s, w, d = E.score(u, W, M)
    a, b = (E.score(u, W, M, m)[0] for m in (1., 2.5))
    line = f"{name}: limit {lim:.1f} dB, shown {s:.2f} wrong {w:.2f}, {d:.1f} m drawn; walls moved 1.0 m {a:.2f}, 2.5 m {b:.2f}: " \
           f"{'ALIVE' if s >= .5 and w <= .3 and max(a, b) < s / 2 else 'DEAD'}"
    if ground is not None:
        g, chance, m, bor = ground_control(u, M, W, ground)
        line += f"\n    ground control: {g:.2f} of {m:.1f} m ground-only wall drawn (chance {chance:.2f}): {'PASS' if g < s / 2 else 'FAIL'}; " \
                f"{bor:.2f} of drawn metres sit on a ground wall and no upper wall"
        has = lanes(u, W)
        at = np.array([q["at"] for q in W])
        bad = [p for k, p in M if not (has[:, k].any() and np.abs(at[has[:, k]] - p).min() <= .3)]
        hist = {}
        for p in bad:
            hist[round(p * 2) / 2] = hist.get(round(p * 2) / 2, 0) + .1
        line += "\n    wrong metres by distance from the west wall: " + ", ".join(f"{k:g} m: {x:.1f}" for k, x in sorted(hist.items(), key=lambda t: -t[1])[:6])
    print(line, flush=True)


if __name__ == "__main__":
    if "--ground" in sys.argv:
        files = {s: f"{RES}/raw_hollow_G502_{s}_d100_noext_fb40.npz" for s in ("west", "east")}
        u, v, (Aw, Ae) = sides(files, focusing(True))
        report("ground check (must be 0.74 / 0.13)", u, v, Aw, Ae, walls("ground"))
        sys.exit()
    if "--control" in sys.argv:
        files = {s: f"{RES}/raw_hollow_G502_{s}_d100_noext_fb40.npz" for s in ("west", "east")}
        u, v, (Aw, Ae) = sides(files, focusing(False))
        report("ground scan scored as if it were upstairs (control must FAIL)", u, v, Aw, Ae, walls("up"), walls("ground"))
        sys.exit()
    files = {r: {s: f"{RES}/raw_hollow_G502_{s}_{tag}.npz" for s in ("west", "east")} for r, (tag, _) in ROWS.items()}
    missing = [f for r in files for f in files[r].values() if not os.path.exists(f)]
    assert not missing, f"not all four upstairs files are here: {missing}"
    for r, (_, zs) in ROWS.items():
        for f in files[r].values():
            q = np.load(f)
            assert float(q["dist"]) == 1.0 and sorted({round(float(z), 2) for z in q["tx"][:, 2]}) == zs, f"{f}: wrong standoff or rows"
    up, ground = walls("up"), walls("ground")
    for blank in (False, True):
        focus = focusing(blank)
        print("--- doors blanked as on the ground floor (extra)" if blank else "--- primary", flush=True)
        maps = {r: sides(files[r], focus) for r in files}
        for r, (u, v, (Aw, Ae)) in maps.items():
            report(f"{r} rows {ROWS[r][1][0]}/{ROWS[r][1][1]} m", u, v, Aw, Ae, up, ground)
        u, v, (Lw, Le) = maps["low"]
        _, _, (Hw, He) = maps["high"]
        report("both row pairs, stronger value (extra)", u, v, np.maximum(Lw, Hw), np.maximum(Le, He), up, ground)
