"""Does the wall rule find walls by the echo or by habit of the house generator? Part 1: at which depth from the nearer side do the long inner walls of the learning villas stand. Part 2: a 'rule' without any radar: draw a wall along every strip 0.3 m wide where the three OTHER villas have one, scored on the villa left out. Learning villas G502 to G505 only."""
import sys, numpy as np
sys.path[:0] = ["sim", "sim/lab"]; import lines4_echo as E, lines4 as Q
VS = ("G502", "G503", "G504", "G505"); H = {v: E.house(v) for v in VS}; L = lambda s: sum(q - p for p, q in s)
for v in VS: print(v, "W", H[v]["W"], "D", round(H[v]["DEPTH"], 2), *(f"| {a}: " + ", ".join(f"{t:.2f} ({L(s):.0f} m)" for t, s in sorted(H[v]["T"][a]) if L(s) >= 3) for a in "xy"))
tot = np.zeros(3)
for v in VS:
    W = dict(x=[], y=[])
    for a in "xy":
        S = H[v]["DEPTH"] if a == "x" else H[v]["W"]
        c = [(min(t, (H[u]["DEPTH"] if a == "x" else H[u]["W"]) - t), t > (H[u]["DEPTH"] if a == "x" else H[u]["W"]) / 2, s) for u in VS if u != v for t, s in H[u]["T"][a] if L(s) >= 6]
        for near, far, s in c: W[a] += [[S - near if far else near, max(0, min(p for p, _ in s)), min(max(q for _, q in s), H[v]["W"] if a == "x" else H[v]["DEPTH"])]]
    s = [float(x) for x in Q.Y.score(W, H[v]["T"])]; print(f"  no radar, long walls of the other three villas copied into {v}: shown {s[0] / s[1]:.2f}, wrong {s[3]:.1f} of {s[2]:.1f} m drawn"); tot += [s[0], s[3], s[2]]
print(f"all: shown {tot[0]:.1f} m, wrong {tot[1]:.1f} of {tot[2]:.1f} m drawn = {tot[1] / max(tot[2], 1e-9):.2f}")
