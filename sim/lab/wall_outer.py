"""What three outer walls do to every wall behind them. CALCULATED, no measurement, straight on, dry, one passage in and one out, no echo back and forth between walls. Solver and ranges of hollow.py, 24 drawn sets of material; the same set is used for all walls, so the differences come from the build-up.
hollow 200: 200 mm hollow block (as in H_hollow). thermal 250: concrete leaf 95 mm, foam 60 mm, leaf 95 mm; the foam is keyed into the leaves (product photos of two UAE makers): 15 mm deep teeth, half and half, 45 mm of foam between them. "slits": an air slit of 8 mm in each leaf, 35 mm under the face, as in the photos (sizes read by eye: ours). thermal 110: 110 mm foam, leaves 70 mm. outside 50: 200 mm hollow block with 50 mm foam and 5 mm render outside.
Leaves: solid concrete, checked by weight: the 200 mm thermo block of a UAE maker weighs 22 kg, with 60 mm foam and solid leaves it would be 24 to 26 kg. Plaster (bill of quantities of a two-storey villa in Dubai): 20 mm outside, 15 mm inside, here for all walls. Foam: eps 1.03, loss 0.0002 (A: usual handbook value).
Depth: how much deeper what stands behind appears than with air in the wall's place, strongest value of the way in and out in the four band parts, mean.
Usage: python wall_outer.py -> results/oneside/wall_outer.txt"""
import os, sys, json; os.environ.update(VILLA="G501", HARD="1"); sys.path[:0] = ["sim", "sim/lab"]; import numpy as np, block_shape as B, hollow as Q, villa as V
B.F = np.linspace(1.6e9, 4.8e9, 161); C0 = B.C0; foam = B.eps(1.03, .0002); air = B.air; fs = open("results/oneside/wall_outer.txt", "w")
def say(*a): print(*a); print(*a, file=fs)
def deep(q):                                                        # q with the air path taken out; two passages, so exp(+i 2 k x) for x m deeper
    x = np.arange(-.2, .8, .005); o = []; v = (q * q).conj()
    for a, b in zip(B.ED[:-1], B.ED[1:]): k = (B.F >= a) & (B.F < b + 1); w = np.hanning(k.sum() + 2)[1:-1]; m = abs(np.exp(4j * np.pi * np.outer(x, B.F[k]) / C0) @ (w * v[k])); o.append((20 * np.log10(m.max() / w.sum()), x[m.argmax()]))
    return np.array(o)
def one(L, per):
    v = np.array([B.layers([(t, [(w, e(f)) for w, e in c]) for t, c in L], f, per, N=6) for f in B.F]); r, q = v.T; tot = sum(t for t, _ in L); q = q * np.exp(-2j * np.pi * B.F * tot / C0); p = deep(q)
    return np.r_[B.peaks(r, .6).mean(), p[:, 0].mean(), 20 * np.log10((abs(q) ** 2).mean()), 100 * p[:, 1].mean(), p[:, 0]]
def walls(r):
    c, p = B.eps(r["eps"], r["loss"]), B.eps(r["pe"], .03); P = lambda t: (t, [(1., p)]); K = lambda t: (t, [(1., c)]); FO = lambda t: (t, [(1., foam)]); mix = (.015, [(.5, c), (.5, foam)]); a = 2 * r["sh"] / .2; web = (r["share"] - a) / (1 - a) * r["period"]; H = B.hollow(r["sh"], web, r["period"], 0, c, p, .2)
    th = lambda f, slit: [P(.02)] + ((lambda l: [K(.035), (.008, [(1., air)]), K(l - .043)] if slit else [K(l)])((.25 - f) / 2 - .0075)) + [mix, FO(f - .015), mix] + ((lambda l: [K(l - .043), (.008, [(1., air)]), K(.035)] if slit else [K(l)])((.25 - f) / 2 - .0075)) + [P(.015)]
    return {"hollow 200": ([P(.02)] + H + [P(.015)], r["period"]), "thermal 250": (th(.06, 0), .1), "thermal 250, slits": (th(.06, 1), .1), "thermal 250, 110 foam": (th(.11, 0), .1), "hollow 200, 50 outside": ([(.005, [(1., p)]), FO(.05)] + H + [P(.015)], r["period"])}
g = np.random.default_rng(5); U = lambda k: float(g.uniform(*Q.RANGE[k])); D = [dict(eps=U("eps"), loss=U("loss"), pe=U("plaster_eps"), share=U("share"), sh=U("shell20"), period=U("period20")) for _ in range(24)]; A = {}
for r in D:
    for n, (L, per) in walls(r).items(): assert abs(sum(w for w, _ in L[-2][1]) - 1) < 1e-9; A.setdefault(n, []).append(one(L, per))
A = {n: np.array(a) for n, a in A.items()}; Z = A["hollow 200"]; q3 = lambda x: f"{np.median(x):6.1f} ({np.percentile(x, 5):.1f} to {np.percentile(x, 95):.1f})"
say("CALCULATED, straight on, dry. Middle (5 to 95 % of 24 draws). Total thickness check mm:", {n: round(1000 * sum(t for t, _ in L)) for n, (L, _) in walls(D[0]).items()})
for n, a in A.items(): say(f"{n:24s} own echo {q3(a[:, 0])} | in and out, as read {q3(a[:, 1])}, once = half {np.median(a[:, 1]) / 2:.1f} | by power {q3(a[:, 2])} | what is behind appears deeper by {q3(a[:, 3])} cm | in and out by band part {np.round(np.median(a[:, 4:], 0), 1)}")
say("\nCHANGE of every wall behind, against hollow 200"); [say(f"{n:24s} as read {q3(a[:, 1] - Z[:, 1])} | by power {q3(a[:, 2] - Z[:, 2])} | deeper by {q3(a[:, 3] - Z[:, 3])} cm") for n, a in A.items()]
say("\nThe even 20 cm slab of the ordinary scans, villas G501 to G540, damp as drawn"); import villa_gen as G, villa_hard as VH; S = []
for n in range(501, 541):
    v = G.make(n); h = VH.make(dict(CUSTOM=dict(V.CUSTOM), **{k: v[k] for k in v if k != "CUSTOM"}), n, V.HB_EPS); es, sg = V.HB_EPS * h["EPSF"]["out"], h["HB_SIG"]["out"]; e = lambda f: es + 1j * sg * (f / 3.2e9) ** .268 / (2 * np.pi * f * B.E0); S.append((*one([(.2, [(1., e)])], .2)[:4], h["HARD_INFO"]["damp_db"]))
S = np.array(S); say(f"{len(S)} villas, extra damp loss {q3(S[:, 4])} dB a wall: own echo {q3(S[:, 0])} | in and out {q3(S[:, 1])} | deeper by {q3(S[:, 3])} cm")
say("\nINNER WALLS, plaster 15 mm both faces: how much deeper what stands behind appears"); T = {}
for r in D:
    c, p = B.eps(r["eps"], r["loss"]), B.eps(r["pe"], .03)
    for n, t, sh in (("hollow 100", .1, .020 + (r["sh"] - .028) / .014 * .008), ("hollow 200", .2, r["sh"])): a = 2 * sh / t; web = (r["share"] - a) / (1 - a) * r["period"]; T.setdefault(n, []).append(one(B.hollow(sh, web, r["period"], .015, c, p, t), r["period"]))
for t in (.1, .2): e = lambda f: 3.5 + 1j * .0543 * (f / 1e9) ** .268 / (2 * np.pi * f * B.E0); T[f"even slab {1000 * t:.0f}"] = [one([(t, [(1., e)])], .2)]
for n, a in T.items(): a = np.array(a); say(f"{n:16s} {q3(a[:, 3])} cm | in and out {q3(a[:, 1])}")
