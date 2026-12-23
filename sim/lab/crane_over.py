"""The two facing sides with antennas over the garden wall (G501, G502, G504), and the higher street scans of G503 and G505. A LOOK at seen houses, not written down before the scans; never a pass. Simulated. Truth only scores.
Union = what either man sees, on one plan: a wall place counts once; two lines of the two sides in one lane within 0.3 m are one line. Each side keeps the frozen rule (crane_far_v4) with its own strips.
  python sim/lab/crane_over.py"""
import sys, io, contextlib, warnings; sys.path[:0] = ["sim", "sim/lab"]; warnings.filterwarnings("ignore")
import numpy as np, crane_far_v4 as F
V, R = F.V, F.R; G = ("ground", "up")

def load(h, s):
    with contextlib.redirect_stdout(io.StringIO()):
        q = R.load(f"results/neon/raw_hollow_{h}_{s}_far20_pole_back10_over.npz"); q["heard"], _, _, q["law"] = V.heard(f"results/neon/raw_hollow_{h}_{s}_far20_pole_back10_over.npz")
    return q

def lines(q, lower=0.): return [(k, p) for k, p in R.lines(q, "C", q["lim"] - lower) if not V.unseen_depth(q, V.from_face(q, p))] if q["heard"] else []
def strip(q, z): return V.unseen_depth(q, V.from_face(q, z))
def walls(q, floors): return [w for w in q["W"] if ("up" if w["z"][0] > 3 else "ground") in floors]

def union(sides, floors=G, shift=0.):
    """sides = [(q, lines)]; returns (places shown, places, wrong lines, judged lines)"""
    q0 = sides[0][0]; P = R.places(dict(q0, W=walls(q0, floors)), shift); All = R.places(q0, shift)
    hit = sum(any(abs(z - p) <= .2 for q, M in sides if not strip(q, z - shift) for j, p in M if j == k) for k, m in enumerate(P) for z in m)
    pool = []
    for q, M in sides:
        new = []
        for k, p in M:
            near = [z for z in All[k] if abs(z - p) <= .3]; st = 2 if any(not strip(q, z - shift) for z in near) else 1 if near else 0
            same = [e for e in pool if e[0] == k and abs(e[1] - p) <= .3]
            if same: same[0][2] = max(same[0][2], st)
            else: new.append([k, p, st])
        pool += new
    return hit, sum(map(len, P)), sum(e[2] == 0 for e in pool), sum(e[2] != 1 for e in pool)

def fmt(sides):
    a, m = union(sides), union(sides, shift=1.); g, u = union(sides, ("ground",)), union(sides, ("up",))
    return f"shown {a[0] / a[1]:.2f} of {a[1] * .1:.1f} m, wrong {a[2] / max(a[3], 1):.2f} of {a[3] * .1:.1f} m, moved 1 m {m[0] / max(m[1], 1):.2f} | ground {g[0] / max(g[1], 1):.2f} of {g[1] * .1:.1f} m, upstairs {u[0] / max(u[1], 1):.2f} of {u[1] * .1:.1f} m"

def agree(q, A, B, shift=0.):
    out = []
    for k, p in A:
        n = [r + shift for j, r in B if abs(j - k) <= 1 and abs(r + shift - p) <= .3]
        if n: out.append((k, p, min(n, key=lambda r: abs(r - p))))
    return out

if __name__ == "__main__":
    tot = {}
    for h in ("G501", "G502", "G504"):
        qa, qb = load(h, "front"), load(h, "back"); A, B = lines(qa), lines(qb)
        print(f"== {h}: face street {qa['law']:+.1f} dB, back {qb['law']:+.1f} dB; garden gap {qa['gap']:.2f} and {qb['gap']:.2f} m; wall type {qa['type']}/{qb['type']}")
        for n, s in (("street alone", [(qa, A)]), ("back alone", [(qb, B)]), ("UNION", [(qa, A), (qb, B)])):
            print(f"   {n:13s} {fmt(s)}"); tot.setdefault(n, []).append(union(s))
        a, b, ab = union([(qa, A)]), union([(qb, B)]), union([(qa, A), (qb, B)])
        print(f"   walls only one side shows: street adds {(ab[0] - b[0]) * .1:.1f} m over back, back adds {(ab[0] - a[0]) * .1:.1f} m over street")
        Mb = [(len(qb["u"]) - 1 - k, p) for k, p in B]
        print(f"   mirrored label on the back file: union {fmt([(qa, A), (qb, Mb)])[:62]}")
        for lower in (0., 8.):
            A8, B8 = lines(qa, lower), lines(qb, lower); both = agree(qa, A8, B8); All = R.places(qa)
            wr = sum(not any(abs(z - p) <= .3 for z in All[k]) for k, p, r in both); d = [abs(p - r) for k, p, r in both if any(abs(z - p) <= .3 for z in All[k])]
            chance = [len(agree(qa, A8, B8, x)) for x in (-2., -1., 1., 2.)]; mir = agree(qa, A8, [(len(qb["u"]) - 1 - k, p) for k, p in B8])
            print(f"   agreeing pieces, limit {lower:.0f} dB lower: {len(both) * .1:.1f} m ({wr * .1:.1f} m on no wall); back moved -2,-1,1,2 m: {[round(c * .1, 1) for c in chance]} m; back mirrored {len(mir) * .1:.1f} m; depth difference on true walls: middle {np.median(d) if d else 0:.2f} m, over 0.2 m in {np.mean(np.array(d) > .2) if d else 0:.2f}")
        for n, q, M in (("street", qa, A), ("back", qb, B)):
            All = R.places(q); e = [min(All[k], key=lambda z: abs(z - p)) - p for k, p in M if any(abs(z - p) <= .3 for z in All[k])]
            bad = [(k, p) for k, p in M if not any(abs(z - p) <= .3 for z in All[k])]
            import villa as H
            with contextlib.redirect_stdout(io.StringIO()): R.S.walls_of(h, "front")
            face = next(w for w in H.WALLS if w["name"] == ("facade" if n == "street" else "back")); op = [(a_, b_) for a_, b_ in face["doors"]] + [(w_[0], w_[1]) for w_ in face.get("windows", [])]
            inop = lambda k: any(a_ <= q["u"][k] <= b_ for a_, b_ in op)
            print(f"   {n}: face has {len(face['doors'])} doors, {len(face.get('windows', []))} windows; wrong lines {len(bad) * .1:.1f} m, {np.mean([inop(k) for k, p in bad]) if bad else 0:.2f} of them in lanes of a face opening ({np.mean([inop(k) for k in range(len(q['u']))]):.2f} of all lanes); signed depth error {np.median(e) if e else 0:+.2f} m")
    for n, L in tot.items():
        s = np.sum(L, 0); print(f"ALL THREE {n:13s} shown {s[0] / s[1]:.3f}, wrong {s[2] / max(s[3], 1):.3f}")
    for h in ("G503", "G505"):
        q = load(h, "front"); print(f"== {h} street over the wall: face {q['law']:+.1f} dB | {fmt([(q, lines(q))])}")
