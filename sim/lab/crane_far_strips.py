"""Share of true inner wall places inside the two unseen strips (1 and 2 garden depths, +-0.25 m), from the house plans alone, no scan. Simulated villas."""
import os, sys, subprocess; sys.path[:0] = ["sim", "sim/lab"]
if len(sys.argv) > 1:
    h = sys.argv[1]; os.environ.update(VILLA=h, HARD="1"); import villa as V
    D = next(w["at"] for w in V.WALLS if w["name"] == "back"); out = []
    for side in ("front", "west", "east", "back"):
        g = V.GAPS[side]; n = lost = 0
        for w in V.WALLS:
            if w.get("grp") != "in" or w["axis"] != ("x" if side in ("front", "back") else "y"): continue
            d = {"front": w["at"], "west": w["at"], "east": 15 - w["at"], "back": D - w["at"]}[side]
            L = w["b"] - w["a"] - sum(b - a for a, b in w["doors"]); n += L; lost += L * (min(abs(d - g), abs(d - 2 * g)) <= .25)
        out.append(f"{side} {lost:.1f} of {n:.1f} m ({lost / n:.2f})")
    print(f"{h}: " + ", ".join(out))
else:
    for h in ("G501", "G502", "G503", "G504", "G505"): subprocess.run([sys.executable, __file__, h])
