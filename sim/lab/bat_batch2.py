"""Bat: furniture rows answered from the generator's own house files (G41 to G46, G101 to G110, G501 to G505; no sealed villa), and roof / two-visit sums. Usage: python bat_batch2.py"""
import os, json, subprocess, sys, numpy as np
here = os.path.dirname(os.path.abspath(__file__)); names = [f"G{i}" for i in [*range(41, 47), *range(101, 111), *range(501, 506)]]
code = "import json,villa as V; print('@'+json.dumps(dict(w=V.WALLS,f=V.FURNITURE),default=lambda o:o.tolist() if hasattr(o,'tolist') else str(o)))"
H = {}
for v in names:
    o = subprocess.run([sys.executable, "-c", code], env=dict(os.environ, VILLA=v, PYTHONPATH=os.path.dirname(here)), capture_output=True, text=True)
    line = [l for l in o.stdout.splitlines() if l.startswith("@")]
    if line: H[v] = json.loads(line[0][1:])
    else: print(v, "not loaded", o.stderr.strip().splitlines()[-1:]); break
if os.environ.get("KEYS"): d = H[names[0]]; print(json.dumps(d["w"][:3])[:600]); print(json.dumps(d["f"][:3])[:600]); sys.exit()
def gap(f, walls):                       # nearest wall face to one of the four sides of the box
    x0, x1, y0, y1, z0, z1 = f["box"]; best = 99.
    for w in walls:
        if w["z"][1] <= z0 or w["z"][0] > z0 + .3: continue
        lo, hi, p0, p1 = (x0, x1, y0, y1) if w["axis"] == "x" else (y0, y1, x0, x1)
        if min(hi, w["b"]) - max(lo, w["a"]) <= .05: continue
        t = w.get("t", .1) / 2; d = max(p0 - (w["at"] + t), (w["at"] - t) - p1, 0.); best = min(best, d)
    return best
F = [(v, f, gap(f, H[v]["w"])) for v in H for f in H[v]["f"]]; g = np.array([q[2] for q in F]); box = np.array([q[1]["box"] for q in F]); dx, dy, hz = box[:, 1] - box[:, 0], box[:, 3] - box[:, 2], box[:, 5] - box[:, 4]; top = box[:, 5] - np.floor((box[:, 4] + .2) / 3.5) * 3.5
print(f"{len(H)} houses, {len(F)} pieces, simulated house files")
print("gap to nearest wall face: under 1 cm %.0f %%, under 4.7 cm %.0f %%, 4.7 to 10 cm %.0f %%, over 10 cm %.0f %%, over 30 cm %.0f %%, over 1 m %.0f %%" % tuple(100 * np.mean(m) for m in (g < .01, g < .047, (g >= .047) & (g <= .1), g > .1, g > .3, g > 1)))
print(f"hide behind rule (top over 1.0 m and gap over 0.3 m): {np.sum((top > 1) & (g > .3))} of {len(F)} pieces; taller than 1.0 m at all: {np.sum(top > 1)}")
print(f"hide inside rule (two sides over 0.6 and 1.2 m, height over 1.8 m): {np.sum((np.minimum(dx, dy) >= .6) & (np.maximum(dx, dy) >= 1.2) & (hz >= 1.8))} of {len(F)}")
cls = sorted({q[1]["cls"] for q in F})
for c in cls:
    m = np.array([q[1]["cls"] == c for q in F]); sizes = {(round(min(a, b), 1), round(max(a, b), 1), round(h, 1)) for a, b, h in zip(dx[m], dy[m], hz[m])}; print(f"  {c:12s} {m.sum():3d} pieces, {len(sizes):2d} different sizes at 0.1 m, gap under 4.7 cm {100 * np.mean(g[m] < .047):.0f} %")
# roof: antenna at height a, D m out from the edge, roof at 7 m; a point h over the roof and x m in from the edge is in sight only if x < D h / (7 - a)
for a in (2.0, 3.5, 5.5):
    for D in (1., 10.):
        print(f"roof: antenna {a} m up, {D:g} m out -> lying (0.2 m) seen within {D * .2 / (7 - a):.2f} m of the edge, standing head (1.7 m) within {D * 1.7 / (7 - a):.2f} m (no parapet)")
# two visits: what is left of a face after subtracting with the antenna d off
F_ = np.linspace(1.6e9, 4.8e9, 401)
print("left after subtraction, dB under the still thing itself: " + ", ".join(f"{1000 * d:g} mm {10 * np.log10(np.mean(np.abs(1 - np.exp(4j * np.pi * F_ * d / 299792458.)) ** 2)):+.1f}" for d in (.0001, .001, .005, .01, .02)))
for tag, m in (("G41-46", [q[0][:2] == "G4" for q in F]), ("G101-110", [len(q[0]) == 4 and q[0][1] == "1" for q in F]), ("G501-505", [q[0][:2] == "G5" for q in F])):
    m = np.array(m); h = g[m]; bs = {(round(min(a, b), 1), round(max(a, b), 1)) for a, b, k in zip(dx[m], dy[m], [q[1]["cls"] for q, mm in zip(F, m) if mm] and dx[m])} if False else None
    print(f"{tag:9s} {m.sum():3d} pieces: gap under 4.7 cm {100 * np.mean(h < .047):.0f} %, 2 to 10 cm {100 * np.mean((h >= .02) & (h <= .1)):.0f} %, over 30 cm {100 * np.mean(h > .3):.0f} %; bed sizes {len({(round(min(a, b), 1), round(max(a, b), 1)) for a, b, q, mm in zip(dx, dy, F, m) if mm and q[1]['cls'] == 'bed'})}, sofa sizes {len({(round(min(a, b), 1), round(max(a, b), 1)) for a, b, q, mm in zip(dx, dy, F, m) if mm and q[1]['cls'] == 'sofa'})}")
# how many inner walls stand between a spot and the clearest of 32 places 1 m outside (plan, ground floor, straight lines, open door = no wall)
def walls_of(v):
    W = [w for w in H[v]["w"] if w["z"][0] <= .5 and w["z"][1] > 1.5]; L = max(w["at"] for w in W if w["axis"] == "y"); D = max(w["at"] for w in W if w["axis"] == "x")
    inner = [w for w in W if w["name"] not in ("facade", "back", "west", "east") and .05 < w["at"] < (D if w["axis"] == "x" else L) - .05]; return inner, L, D
def crosses(P, A, w):
    i = 1 if w["axis"] == "x" else 0; j = 1 - i
    if (P[i] - w["at"]) * (A[i] - w["at"]) >= 0: return False
    q = P[j] + (A[j] - P[j]) * (w["at"] - P[i]) / (A[i] - P[i]); return w["a"] <= q <= w["b"] and not any(a <= q <= b for a, b in w["doors"])
for v in [f"G{i}" for i in range(501, 506)]:
    inner, L, D = walls_of(v); pl = [(q, -1.) for q in np.linspace(1.2, L - 1.2, 9)] + [(q, D + 1.) for q in np.linspace(1.2, L - 1.2, 9)] + [(x, q) for x in (-1., L + 1.) for q in np.linspace(1.2, D - 1.2, 7)]
    N = np.array([[sum(crosses(np.array([x, y]), np.array(a), w) for w in inner) for a in pl] for x in np.arange(.5, L - .4, .5) for y in np.arange(.5, D - .4, .5)]); m = N.min(1)
    print(f"{v}: {len(N)} spots, clearest place needs 0 / 1 / 2 / 3+ inner walls: " + " / ".join(f"{100 * np.mean(m == k):.0f} %" for k in (0, 1, 2)) + f" / {100 * np.mean(m >= 3):.0f} %; spots with 4 or fewer of 32 places free of inner walls: {100 * np.mean((N == 0).sum(1) <= 4):.0f} %")
for shut in (False, True):
    for v in [f"G{i}" for i in range(501, 506)]:
        inner, L, D = walls_of(v); W2 = [dict(w, doors=[]) if shut else w for w in inner]; pl = [(q, -1.) for q in np.linspace(1.2, L - 1.2, 9)] + [(q, D + 1.) for q in np.linspace(1.2, L - 1.2, 9)] + [(x, q) for x in (-1., L + 1.) for q in np.linspace(1.2, D - 1.2, 7)]
        N = np.array([[sum(crosses(np.array([x, y]), np.array(a), w) for w in W2) for a in pl] for x in np.arange(.5, L - .4, .5) for y in np.arange(.5, D - .4, .5)]); n0 = (N == 0).sum(1); m = N.min(1)
        print(f"{v} {'doors taken as wall' if shut else 'doors open'}: places of 32 with no inner wall in the way, middle {np.median(n0):.0f}, 1 spot in 10 has at most {np.quantile(n0, .1):.0f}; no clear place {100 * np.mean(m >= 1):.0f} % of spots; best place still crosses 2+ walls {100 * np.mean(m >= 2):.0f} %")
# same, but a place counts only if the line leaves it within so many degrees of its facing direction (straight into the house side it stands on)
for ang in (60, 45):
    for v in [f"G{i}" for i in range(501, 506)]:
        inner, L, D = walls_of(v); pl = [((q, -1.), (0, 1)) for q in np.linspace(1.2, L - 1.2, 9)] + [((q, D + 1.), (0, -1)) for q in np.linspace(1.2, L - 1.2, 9)] + [((x, q), (1 if x < 0 else -1, 0)) for x in (-1., L + 1.) for q in np.linspace(1.2, D - 1.2, 7)]
        cos = np.cos(np.radians(ang)); n0 = []
        for x in np.arange(.5, L - .4, .5):
            for y in np.arange(.5, D - .4, .5):
                P = np.array([x, y]); n0.append(sum((P - a) @ u / np.linalg.norm(P - a) >= cos and not any(crosses(P, np.array(a), w) for w in inner) for a, u in pl))
        n0 = np.array(n0); print(f"{v} within {ang} deg, doors open: clear places, middle {np.median(n0):.0f}, 1 spot in 10 at most {np.quantile(n0, .1):.0f}, none at all {100 * np.mean(n0 == 0):.0f} % of spots")
