"""CEILING of the door finder, from the plans of G501 to G504 alone, no scan. Which inner doorways can a flat echo ever show to two men, one before the front and one behind the back? Geometry only (calculated).
readable: the wall runs along the front, is the FIRST wall from that man in most of the doorway's lanes; clear: and no furniture within 1 m before the doorway on that man's side, at door height. One man is enough.
  python sim/lab/crane_door_ceiling.py"""
import os, sys, subprocess, numpy as np
if len(sys.argv) < 2:
    T = np.zeros((2, 4), int); print("house floor    state | all doorways | in walls running away (never) | first wall for a man | and clear of furniture")
    for h in ("G501", "G502", "G503", "G504"):
        for l in subprocess.run([sys.executable, __file__, h], env=dict(os.environ, VILLA=h, HARD="1"), capture_output=True, text=True, check=True).stdout.split("\n"):
            if l.startswith("ROW"):
                _, fl, st, a, r, f, c = l.split(); n = np.array([int(a), int(r), int(f), int(c)]); T[int(st == "shut")] += n
                print(f"{h}  {fl:8s} {st:5s} | {n[0]:3d} | {n[1]:3d} | {n[2]:3d} | {n[3]:3d}")
    for name, n in (("open", T[0]), ("shut", T[1]), ("ALL", T[0] + T[1])): print(f"FOUR HOUSES {name:4s}: {n[0]} doorways, {n[1]} run away ({n[1] / n[0]:.2f}), {n[2]} first-wall ({n[2] / n[0]:.2f}), {n[3]} first-wall and clear ({n[3] / n[0]:.2f})")
    sys.exit()
sys.path[:0] = ["sim", "sim/lab"]; import villa as V
inner = [w for w in V.WALLS if w.get("grp") == "in"]; leaf = [f["box"] for f in V.FURNITURE if f["cls"] == "door"]; stuff = [f["box"] for f in V.FURNITURE if f["cls"] not in ("door", "gate", "car")]
for fl, up in (("ground", False), ("upstairs", True)):
    W = [w for w in inner if (w["z"][0] > 3) == up]; z0 = 3.5 if up else 0.0; out = {s: np.zeros(4, int) for s in ("open", "shut")}
    for w in W:
        along = 0 if w["axis"] == "x" else 1
        for a, b in w["doors"]:
            def leafhere(B): m = (B[2 * along] + B[2 * along + 1]) / 2; o = (B[2 * (1 - along)] + B[2 * (1 - along) + 1]) / 2; return a < m < b and abs(o - w["at"]) < .15 and abs(B[4] - z0) < .5
            st = "shut" if any(leafhere(B) for B in leaf) else "open"; n = out[st]; n[0] += 1
            if w["axis"] != "x": n[1] += 1; continue
            first = clear = False
            for sign in (1, -1):      # +1 the front man (nearer is smaller y), -1 the back man
                behind = [any(o is not w and o["axis"] == "x" and o["a"] < x < o["b"] and not any(c <= x <= e for c, e in o["doors"]) and sign * (w["at"] - o["at"]) > .2 for o in W) for x in np.arange(a, b + .01, .1)]
                if np.mean(behind) >= .5: continue
                first = True; lo, hi = sorted((w["at"] - sign * 1.0, w["at"] - sign * .06))
                if not any(B[0] < b and B[1] > a and B[2] < hi and B[3] > lo and B[4] < z0 + 2.1 and B[5] > z0 + .05 for B in stuff): clear = True
            n[2] += first; n[3] += clear
    for s, n in out.items(): print("ROW", fl, s, *n)
