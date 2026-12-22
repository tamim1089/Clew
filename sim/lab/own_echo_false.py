"""Where do the wrong walls of the score with the radar's own echo stand? A wrong wall within 0.3 m of the standing distance a (seen from the side it is parallel to) can be the own echo. Learning villas only. Usage: VILLA=G505 python sim/lab/own_echo_false.py"""
import os, json, villa as V
v = os.environ["VILLA"]; W, D = 15., V.OUT["depth"]; a = V.DISTS; print(v, "depth", round(D, 2), "standing distances", {s: round(float(x), 2) for s, x in a.items()})
at = dict(x=[("front", a["front"]), ("back", D - a["back"])], y=[("west", a["west"]), ("east", W - a["east"])])
T = [(w["axis"], w["at"], w["a"], w["b"]) for w in V.WALLS if w["grp"] not in ("out", "bnd") and w["z"][0] <= 1.5 < w["z"][1] and w["z"][0] <= 1]
for r in ("v8_score", "v8_own2", "v8_own3"):
    for f, n in (("clean1_band0", "cleaned"), ("clean0_band0", "as scanned")):
        o = json.load(open(f"data/err/{r}/score_{f}.json"))["pass 2 0.05"][v]
        for ax in "xy":
            for t, p, q in [z[:3] for z in o[-1][ax]]:
                ok = sum(max(0, min(q, w[3] + .3) - max(p, w[2] - .3)) for w in T if w[0] == ax and abs(w[1] - t) <= .3); near = [f"{s} {t - k:+.2f} m" for s, k in at[ax] if abs(t - k) <= .3]
                print(f"  {r:9s} {n:10s} {ax} at {t:5.2f} from {p:5.2f} to {q:5.2f}: {q - p:4.1f} m, {min(ok, q - p):4.1f} m on a true wall", "| at the standing distance of " + ", ".join(near) if near else "")
