"""Raven: what the wrong ground floor lines of G902 are (seen after scoring). Frozen reader, plan() as raven_house; truth only explains."""
import sys, io, contextlib, warnings; sys.path[:0] = ["sim", "sim/lab"]; warnings.filterwarnings("ignore")
import numpy as np
h = sys.argv[1]
src = open("sim/lab/raven_house.py").read()
with contextlib.redirect_stdout(io.StringIO()):
    import crane_own_height as C
    ns = {"json": None}; exec(src[src.index("METHOD ="):src.index("def work():")].replace('h = sys.argv[1]; choose = "--choose" in sys.argv\n', "choose = False\n").replace('assert not choose or h in ("G501", "G502", "G503", "G504"), "--choose is for seen houses only"\n', ""), {**globals(), "sys": sys}, ns) if False else None
    rns = {}; exec(open("sim/lab/raven_reader.py").read().split("\ndef show(")[0], rns)
    Q = [C.load(C.path(h, s, "over")) for s in ("front", "back")]
    M = [rns["read"](q) for q in Q]
import villa as H
print("keys", sorted(k for k in Q[0] if k not in ("v", "Az", "W")))
for q, m, s in zip(Q, M, ("front", "back")):
    print(s, "gap %.2f deep %.2f flip %s type %s lim %.1f law %.1f heard %s n %d u %.2f..%.2f" % (q["gap"], q["deep"], q["flip"], q["type"], q["lim"], q["law"], q["heard"], len(q["u"]), q["u"][0], q["u"][-1]))
    d = {}
    for k, p in m: d.setdefault(round(p, 2), []).append(k)
    for p, ks in sorted(d.items()): print("   drawn at y-depth %.2f (from own man %.2f): lanes %d, u %.1f..%.1f" % (p, q["deep"] - p if q["flip"] else p, len(ks), q["u"][min(ks)], q["u"][max(ks)]))
    for w in sorted(q["W"], key=lambda w: w["at"]): print("   W %s at %.2f a %.1f b %.1f z %.1f-%.1f doors %s win %d grp %s" % (w["name"], w["at"], w["a"], w["b"], *w["z"], [tuple(round(float(x), 1) for x in dd) for dd in w["doors"]], len(w.get("windows", [])), w.get("grp")))
info = getattr(H, "HARD_INFO", {})
print("info", {k: info.get(k) for k in ("garden_wall_m", "ceiling_m", "street_m", "beam_m")}, "BOUNDARY", getattr(H, "BOUNDARY", None), "H", getattr(H, "BOUNDARY_H", None))
for w in getattr(H, "BEHIND", []): print("   BEHIND", w["name"], w["axis"], w["at"], w["z"])
F_, Cu = H.FURNITURE, H.CUSTOM
items = list(F_.items() if isinstance(F_, dict) else enumerate(F_)) + list(Cu.items() if isinstance(Cu, dict) else enumerate(Cu))
for n, x in items:
    b = x.get("box", x.get("b")) if isinstance(x, dict) else x[0] if isinstance(x, (tuple, list)) else x
    try:
        x0, x1, y0, y1, z0, z1 = b[:6]
        if (9.6 < (y0 + y1) / 2 < 11.4 or 6.0 < (y0 + y1) / 2 < 6.9) and z1 > 2.5: print("   F", n, [round(float(v), 2) for v in b[:6]])
    except Exception: print("   F?", str(n), str(x)[:80]); break
for q, s in zip(Q, ("front", "back")):
    z = np.load(C.path(h, s, "over")); print(s, "antenna z tx", sorted(set(np.round(z["tx"][:, 2], 2).tolist())), "rx", sorted(set(np.round(z["rx"][:, 2], 2).tolist())))
    d = np.arange(0.0, 8.01, .2); at = q["deep"] - d if q["flip"] else d
    A = np.array([np.interp(at, q["v"], np.maximum(c, -80.)) for c in q["Az"]])
    lanes = {"all": np.arange(len(q["u"])), "u<5": np.flatnonzero(q["u"] < 5), "u>6.3": np.flatnonzero(q["u"] > 6.3)}
    for n, k in lanes.items(): print("  ", s, n, "level by depth from own face (0.2 m):", " ".join(f"{a:.0f}" for a in A[k].mean(0)))
    for w in q["W"]:
        if w["z"][0] > 3: continue
        dep = q["deep"] - w["at"] if q["flip"] else w["at"]
        k = np.flatnonzero((q["u"] > w["a"]) & (q["u"] < w["b"]))
        for a, b in w["doors"]: k = k[(q["u"][k] < a) | (q["u"][k] > b)]
        dd = np.arange(dep - .35, dep + .16, .05); at = q["deep"] - dd if q["flip"] else dd
        lv = np.array([np.interp(at, q["v"], np.maximum(c, -80.)) for c in q["Az"][k]]).mean(0)
        g = q["gap"]; mask = min(abs(dep - 0.1 - g), abs(dep - 0.1 - 2 * g)) <= .25
        print("  ", s, "wall", w["name"], "depth %.2f" % dep, "best level %.0f dB at %.2f, limit %.1f, in garden strip %s" % (lv.max(), dd[lv.argmax()], q["lim"], mask))
rns["OFFSET"] = 0.
import crane_over as O
for off in (0.25, 0.0):
    rns["OFFSET"] = off; S = [(q, rns["read"](q)) for q in Q]; a = O.union(S, ("ground",))
    print("LOOK offset", off, "ground shown %d of %d places, wrong %d of %d" % a)
