"""Why does the edge factor per tone change some links by 3 to 7 dB? For the worst links behind the outer wall only: strongest paths with kind, sheet, material, distance to the shadow and mirror edge, strength with and without the factor at five tones; then the worst one with the body moved in 1 cm steps. Simulated.
Usage: people_v4_worst.py <tones.npz> <out.npz>      (same VILLA, PSIDE, Q, RAYS ... as the run that made tones.npz)"""
import os, sys, numpy as np, people_v4_paths as P4, sionna.rt as RT, fast_sum, hollow_rims as X
W, V, PA = P4.W, P4.V, P4.PA; Z = np.load(sys.argv[1]); G, ant, P = Z["G"], Z["ant"], Z["P"]; B = [(x, y, z) for z in (1.2, .2) for x, y in P]; F = np.asarray(W.FREQS); T5 = np.array([1.6e9, 2.4e9, 3.2e9, 4.0e9, 4.8e9]); os.environ["VILLA"] += f"_worst{os.getpid()}"
def walls(a, b):
    c = 0
    for w in V.WALLS:
        if not w["z"][0] < 1.1 < w["z"][1]: continue
        k = 1 if w["axis"] == "x" else 0; u, v = a[k] - w["at"], b[k] - w["at"]
        if u * v < 0: s = a[1 - k] + (b[1 - k] - a[1 - k]) * u / (u - v); c += w["a"] <= s <= w["b"]
    return max(c - 1, 0)
db = lambda x: 20 * np.log10(np.maximum(np.abs(x), 1e-20)); lv = 10 * np.log10(np.maximum((np.abs(G) ** 2).mean(-1), 1e-30)); d = lv[1] - lv[0]; nw = np.array([walls(ant[3], b) for b in B]); d[:, nw > 0] = 9; o = np.argsort(d, None); worst = []
for k in o:                                                       # three different bodies
    j, b = np.unravel_index(k, d.shape)
    if b not in [q[1] for q in worst]: worst.append((int(j), int(b)))
    if len(worst) == 3: break
xml, objs = W.build("A_bnd"); W.PANEL_W = 99.0; W.COUPLING_RESIDUAL_DB = -400.0; keep, n = RT.PlanarArray, [0]
def arr(**k): n[0] += 1; return keep(**(dict(k, pattern="iso", polarization="V") if n[0] % 2 == 0 else k))
RT.PlanarArray = arr; W.YAW_DEG = PA.A.YAW[os.environ.get("PSIDE", "back")]; X.switch_H(W, True); got = {}
def sums(m, a, tau, f, fc, *k):
    v, on = X.edge_tones(a, tau, f, fc, m, X._H["sums"]); X._H["pair"] = m; a = np.asarray(a).reshape(len(m), -1)[:, 0] if np.asarray(a).shape[0] == len(m) else np.asarray(a).reshape(-1, len(m))[0]; t = P4.TONES; got.update(m=m, a=a, tau=tau, fac=P4.edge_factor(T5), full=P4.edge_factor(F), last=dict(X._S["last"]), geo=X._S["geo"], paths=X._H["paths"], names={int(o_.object_id): k_ for k_, o_ in X._H["sc"].objects.items()}); return v, on
fast_sum.tone_sums = sums; KIND = {1: "mirror", 4: "through", 8: "EDGE"}
def sheet(nm): o_ = objs[nm]; return f"{nm} ({o_['mat']} {o_['t'] * 100:.0f} cm)"
def trace(j, pts): got.clear(); P4.window(xml, objs, [(*ant[j], "p")], [(*q, "p") for q in pts], n)
# 1 cm steps across the shadow edge: SWEEP = "link:piece" picks the edge; the field of all paths, and of the straight path plus the edges of the outer wall only
if os.environ.get("SWEEP"):
    r, nm = os.environ["SWEEP"].split(":"); j, b = worst[int(r) - 1]; trace(j, [B[b]]); I, O, Y, st = got["paths"]; L = got["last"]; a_ = np.array(ant[j], float); b0 = np.array(B[b], float); best = None
    for g, p in enumerate(L["p"]):
        e = int(L["d"][g])
        if got["names"].get(int(O[e, p])) != nm or e or (I[1:, p] > 0).any(): continue
        if best is None or abs(got["a"][p]) > best[0]: best = (abs(got["a"][p]), Y[e, p].astype(float))
    v = best[1]; t = (b0[1] - a_[1]) / (v[1] - a_[1]); c = a_ + (v - a_) * t; off = c - b0; k = 0 if abs(off[0]) > abs(off[2]) else 2; u = np.eye(3)[k]; s = off[k] + np.arange(-16, 16) * .01 + .005; pts = b0 + s[:, None] * u; print(f"\nSWEEP link {r}, edge of {nm} at {v.round(3).tolist()}, body moved along {'xyz'[k]} from {pts[0].round(2).tolist()} to {pts[-1].round(2).tolist()}, shadow edge expected in the middle"); R = {q: np.zeros((32, 5), complex) for q in ("all without", "all with", "outer without", "outer with")}; info = []
    for h in (0, 16):
        trace(j, pts[h:h + 16]); m, a, tau, fac = np.asarray(got["m"]), got["a"], got["tau"], got["fac"]; I, O, Y, st = got["paths"]; w = a[:, None] * np.exp(-2j * np.pi * tau[:, None] * (T5 - W.FC)); first = np.array([got["names"].get(int(q), "") for q in O[0]]); one = (I[0] > 0) & ~(I[1:] > 0).any(0) & np.isin(I[0], (4, 8)) & (np.abs(Y[0, :, 1] - v[1]) < .3)
        for q in range(16):
            z = m == q; R["all without"][h + q] = w[z].sum(0); R["all with"][h + q] = (w * fac)[z].sum(0); z = z & one; R["outer without"][h + q] = w[z].sum(0); R["outer with"][h + q] = (w * fac)[z].sum(0); x = z & (I[0] == 4); info.append((sorted(set(first[x])), int((z & (I[0] == 8)).sum()), np.degrees(np.angle(fac[x][0])).round(0).astype(int).tolist() if x.any() else None))
    last = None
    for q, (nm_, ne, ph) in enumerate(info):
        if nm_ != last: print(f"   from step {q} ({(q - 15.5):+.1f} cm): straight path through {nm_}, turn of its factor at the 5 tones {ph}, edges {ne}"); last = nm_
    for q, x in R.items():
        print(f"   {q:14s} 1.6 GHz dB", db(x[::2, 0]).round(0).astype(int).tolist(), "\n                  4.8 GHz dB", db(x[::2, 4]).round(0).astype(int).tolist())
        print("                  largest step between neighbours / mean size, 1.6 2.4 3.2 4.0 4.8 GHz:", (np.abs(np.diff(x, axis=0)).max(0) / np.abs(x).mean(0)).round(2).tolist(), "typical step", (np.median(np.abs(np.diff(x, axis=0)), 0) / np.abs(x).mean(0)).round(2).tolist(), "at step", np.abs(np.diff(x, axis=0)).argmax(0).tolist())
    np.savez(sys.argv[2], s=s, pts=pts, v=v, ant=a_, tones=T5, **{q.replace(" ", "_"): x for q, x in R.items()}); sys.exit()
for r, (j, b) in enumerate(worst):
    trace(j, [B[b]]); a, tau, fac = got["a"], got["tau"], got["fac"]; I, O, Y, st = got["paths"]; L = got["last"]; pos = {int(p): q for q, p in enumerate(L["p"])}; w = a[:, None] * np.exp(-2j * np.pi * tau[:, None] * (T5 - W.FC)); s0, s1 = w.sum(0), (w * fac).sum(0); full = a[:, None] * np.exp(-2j * np.pi * tau[:, None] * (F - W.FC)); H0, H1 = full.sum(0), (full * got["full"]).sum(0)
    print(f"\nLINK {r + 1}: antenna {j} at {ant[j].round(2).tolist()}, body {np.round(B[b], 2).tolist()} | change in the file {d[j, b]:+.1f} dB, in this trace {10 * np.log10((np.abs(H1) ** 2).mean() / (np.abs(H0) ** 2).mean()):+.1f} dB | paths {len(a)}, with an edge {len(pos)}"); print("  sum without the factor, dB at 1.6 2.4 3.2 4.0 4.8 GHz", db(s0).round(1).tolist(), "\n  sum with it              ", db(s1).round(1).tolist(), "\n  sum / sum of sizes, without", (np.abs(s0) / np.abs(w).sum(0)).round(2).tolist(), "with", (np.abs(s1) / np.abs(w * fac).sum(0)).round(2).tolist())
    for q in np.argsort(-np.abs(w * fac).max(1))[:7]:
        hit = [(int(I[e, q]), got["names"].get(int(O[e, q]), "?"), Y[e, q]) for e in range(len(I)) if I[e, q]]; print(f"  path {tau[q].real * 299792458:.3f} m: " + " > ".join(f"{KIND.get(k_, k_)} {sheet(nm)}" for k_, nm, _ in hit)); print("     size dB without", db(w[q]).round(1).tolist(), "with", db(w[q] * fac[q]).round(1).tolist())
        if q in pos:
            g = pos[q]; e = int(L["d"][g]); v_ = Y[e, q].astype(float); a_ = (Y[e - 1, q] if e else st[q]).astype(float); nx = [Y[e + 1, q]] if e + 1 < len(I) and I[e + 1, q] else [np.array(B[b])]; ki, ko = v_ - a_, np.array(nx[0], float) - v_; ki /= np.linalg.norm(ki); ko /= np.linalg.norm(ko); N = got["geo"][3][g]; kr = ki - 2 * (ki @ N) * N; ang = lambda x: np.degrees(np.arccos(np.clip(x @ ko, -1, 1))); s2 = float(L["s2"][g])
            print(f"     edge at {v_.round(2).tolist()}, bend from straight on {ang(ki):.2f} deg = {np.radians(ang(ki)) * s2:.2f} m beside the shadow edge at the body, from the mirror way {ang(kr):.1f} deg | joint with a neighbour sheet: {bool(L['jt'][g])} | S {abs(L['S'][g]):.2f} M {abs(L['M'][g]):.2f} lower part {abs(L['low'][g]):.2f} | factor size", np.abs(fac[q]).round(2).tolist(), "turn deg", np.degrees(np.angle(fac[q])).round(0).astype(int).tolist())
    f_ = np.abs(got["full"][list(pos)]); share = np.abs(a[list(pos)]) ** 2; print("  factor over all edge paths, 50 90 99 100 %: at 1.6 GHz", np.quantile(np.abs(fac[list(pos), 0]), [.5, .9, .99, 1]).round(2).tolist(), "at 3.2", np.quantile(np.abs(fac[list(pos), 2]), [.5, .9, .99, 1]).round(3).tolist(), "at 4.8", np.quantile(np.abs(fac[list(pos), 4]), [.5, .9, .99, 1]).round(2).tolist())
