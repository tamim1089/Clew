"""Wolf: what the height cut hides. Saved marks, simulated. A mark is 'person' or 'low' as people_v3_decide calls it; matched to the true person or cat within 1 m."""
import sys, numpy as np, io, contextlib
sys.path.insert(0, "sim/lab")
with contextlib.redirect_stdout(io.StringIO()): import people_owl_ghost as G
for name, pat in G.SETS:
    n = {}
    for r in G.recs(pat):
        items = [("person " + (r.get("post") or ["?"] * 9)[x], p) for x, p in enumerate(r["people"])] + [("cat", r["cat"])]; um, ut = {}, set()
        M = [(y, m, i) for y, (m, i) in enumerate(zip(r["found"], r["info"])) if m[2] + r.get("low", 6) > 6.0 - 1e-9]
        for q, t, y in sorted((np.hypot(p[0] - m[0], p[1] - m[1]), t, y) for t, (_, p) in enumerate(items) for y, m, i in M):
            if q <= 1 and t not in ut and y not in um: ut.add(t); um[y] = items[t][0]
        for y, m, i in M:
            call = "person" if G.DE.W[0] + float(np.dot(G.DE.W[1:], G.DE.feat(m, dict(i, **r["full"][y]) if "full" in r else i, r["villa"])[1])) >= G.DE.KCUT else "low"
            k = um.get(y, "nothing there"); n.setdefault(k, {"person": 0, "low": 0})[call] += 1
    print(name, n)
