"""Where do the false wall echoes come from, part 3: classes and table from the path groups of fake_paths.py (upper-floor agent, 2026-12-22). Simulated.
A place belongs to the class with the largest part of the picture value, counted with sign: part = sum over height pairs of Re(class x conj(total)) / |total|^2; all parts add to 1. Main paths = strongest groups until less than half of the energy is left over.
Usage: python sim/lab/fake_table.py <folder with place files> [all]"""
import sys, json, glob, os, numpy as np
OWN = ("facade", "back", "east", "west"); GARD = ("boundary", "plot_"); NEXT = ("next_", "behind_")
def cls(key):
    if key.startswith("("): return "small paths together"
    T = [t.split(" ", 1) for t in key.split(" > ") if " " in t]; n = [t[1] for t in T]; has = lambda *p: any(m.startswith(p) for m in n); flat = has("ground", "slabs", "ceilings")
    if has(*NEXT): return "neighbour copy" + (", by the ground" if flat else "")
    if has(*GARD): return "garden wall copy" + (", by the ground" if flat else "")
    if flat: return "ground or ceiling"
    if has("furn_", "stairs", "live_", "columns"): return "furniture or stairs"
    if any(t[0] == "edge" and ("window" in t[1] or "door" in t[1]) for t in T): return "window or door edge"
    ax = {("x" if m.split()[0] in ("facade", "back") or "_x_" in m else "y") for m in n}; inner = sum(m.startswith(("g_", "f_")) for m in n)
    if len(ax) > 1: return "corner of two walls"
    if len(T) >= 2 and inner: return "bounces between own walls"
    if inner: return "one inner wall (slanted or other floor)"
    return "outer wall alone"
INSIDE = "inside" in sys.argv
def cls3(key):
    """Classes of the third list: what stands inside, furniture by itself."""
    if key.startswith("("): return "small paths together"
    n = [t.split(" ", 1)[1] for t in key.split(" > ") if " " in t]; has = lambda *p: any(m.startswith(p) for m in n); own = ("furn_ac_unit", "furn_gate", "furn_behind", *(f"furn_door_{o}" for o in OWN)); door = any(m.startswith("furn_door") and not m.startswith(own) for m in n); furn = any(m.startswith(("furn_", "columns")) and not m.startswith(own + ("furn_door",)) for m in n); wall = has("g_", "f_"); out = has(*NEXT, *GARD, "ground")
    if has("live_"): return "people"
    if furn: return "furniture"
    if has("stairs"): return "stairs"
    if door or any(t.startswith(("edge g_", "edge f_")) for t in key.split(" > ")): return "edge of an inner wall, or inner door"
    if wall and out: return "inner wall with garden wall, ground or neighbour"
    if has("slabs", "ceilings"): return "ceiling or slab"
    if wall: return "inner walls alone (corner, slanted, several, upper floor)"
    return "outside only (the shell should have it)"
def read(f):
    j = json.load(open(f)); z = lambda q: np.array(q)[:, 0] + 1j * np.array(q)[:, 1]; T = z(j["traced"]); E = (abs(T) ** 2).sum(); part = {}; main = []; P = 0; left = 1.
    for g in j["groups"]:
        c = z(g["c"]); k = (cls3 if INSIDE else cls)(g["key"]); part[k] = part.get(k, 0) + float((c * T.conj()).real.sum() / E)
        if left >= .5 and not g["key"].startswith("("): P = P + c; left = float((abs(T - P) ** 2).sum() / E); main.append((g["key"], 10 * np.log10((abs(c) ** 2).sum() / E), g["example"]))
    part["not explained"] = 1 - sum(part.values()); return j, T, part, main, left
if __name__ == "__main__":
    R = [read(f) for f in sorted(glob.glob(sys.argv[1] + "/G*.json"))]; N = {}
    for j, T, part, main, left in R:
        o = sorted(part.items(), key=lambda t: -t[1]); k = o[0][0] if o[0][1] >= .5 and left < .5 else "not explained"; N.setdefault(k, []).append(j["over"]); sc = np.array(j["scan"]); tr = np.array(j["traced"]); print(f"{j['villa']} {j['place']:2d} {j['side']:5s} x {j['x']:5.1f} depth {j['d']:5.2f} {j['db']:6.1f} dB, over a wall {j['over']:5.1f}, {j['behind']:6s} | {k}: " + ", ".join(f"{a} {b:.2f}" for a, b in o[:3]) + f" | trace against scan {10 * np.log10(((sc - tr) ** 2).sum() / (sc ** 2).sum()):.0f} dB")
        for q in main[: (99 if "all" in sys.argv else 3)]: print(f"        {q[1]:5.1f} dB at {q[2]['depth']:.2f}: " + " > ".join(t + str(p) for t, p in q[2]["way"]))
    print(f"\n{len(R)} places"); [print(f"  {k:42s} {len(v):3d}  {len(v) / len(R):.2f}   middle {np.median(v):5.1f} dB over a wall") for k, v in sorted(N.items(), key=lambda t: -len(t[1]))]
