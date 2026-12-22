"""The officer's picture from 20 m: rule C (frozen, crane_far_c.py) per face, floors said apart, and two faces in one plan with one score. Also reads far20_*_aim files. Simulated. Truth only scores.
  python sim/lab/crane_far_two.py <far20 front file> [<far20 west/east/back file> ...]
Not looked at: depths within 0.25 m of one and two garden depths behind each scanned face. Walls and lines there are left out of shown and of wrong.
Floor of a line (Hawk's sign, his threshold 0.035 m, nothing set here): the same echo, sought within 0.2 m in the lane, from the 2.3 m row pairs alone and from the 2.8 m row pairs alone.
  0.035 m or more deeper from 2.3 m -> "upstairs"; under that -> "ground"; no peak in one of the two, or no such rows in the file -> "not known"."""
import sys, os, json, glob, hashlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_score as S, crane_far_c as R, crane_controls as C
assert hashlib.sha256(open("sim/lab/crane_far_c.py", "rb").read()).hexdigest()[:16] == "09fa4ab3cf182ec5"
STRIP, SIGN, TMP = .25, .035, "/tmp/claude-1000/s/314614984985/scratchpad"

def unseen_depth(q, depth): return min(abs(depth - q["gap"]), abs(depth - 2 * q["gap"])) <= STRIP
def from_face(q, v): return q["deep"] - v if q["flip"] else v

def face(f):
    q = R.load(f); M = [(k, p) for k, p in R.lines(q, "C") if not unseen_depth(q, from_face(q, p))]
    return q, M

def score(q, M, floors, shift=0.):
    """(places hit, places, wrong lines, lines) against the walls of the given floors, the strips left out"""
    W = [w for w in q["W"] if ("up" if w["z"][0] > 3 else "ground") in floors]
    P = [[z for z in m if not unseen_depth(q, from_face(q, z - shift))] for m in R.places(dict(q, W=W), shift)]; got = {}
    for k, p in M: got.setdefault(k, []).append(p)
    hit = sum(any(abs(z - p) <= .2 for p in got.get(k, [])) for k, m in enumerate(P) for z in m)
    return np.array([hit, sum(map(len, P)), sum(not any(abs(z - p) <= .3 for z in P[k]) for k, p in M), len(M)], float)

def say(label, a, m1, m2, cut):
    h, n, w, d = a
    print(f"{label}: shown {h / max(n, 1):.2f} of {n * .1:.1f} m, wrong {w / max(d, 1):.2f} of {d * .1:.1f} m | walls moved 1.0 m {m1[0] / max(m1[1], 1):.2f}, 2.5 m {m2[0] / max(m2[1], 1):.2f} | walls cut: {cut:.1f} m drawn", flush=True)

def floor_of(f, q, M):
    d = dict(np.load(f)); tz, rz = np.round(d["tx"][:, 2], 2), np.round(d["rx"][:, 2], 2); maps = []
    for z in (2.3, 2.8):
        k = (tz == np.float32(z).round(2)) & (rz == np.float32(z).round(2))
        if not k.any(): return ["not known"] * len(M)
        p = f"{TMP}/row{int(z * 10)}_{os.path.basename(f)}"; np.savez(p, **dict(d, H_hollow=d["H_hollow"][k], tx=d["tx"][k], rx=d["rx"][k]))
        _, _, _, _, _, Az, _, _ = S.one(p, q["h"], q["side"]); maps.append(Az)
        os.remove(p)
        for x in glob.glob(f"{TMP}/late_row{int(z * 10)}_*"): os.remove(x)
    out = []
    for k, p in M:
        peak = from_face(q, p) + S.B_SHIFT; got = []
        for A in maps:
            depth = from_face(q, q["v"]); j = np.flatnonzero((np.abs(depth - peak) <= .2) & (A[k] > -900)); 
            if not len(j): break
            i = j[A[k, j].argmax()]
            if not 0 < i < len(depth) - 1 or A[k, i] < max(A[k, i - 1], A[k, i + 1]): break
            a, b, c = A[k, i - 1], A[k, i], A[k, i + 1]; den = a - 2 * b + c; got.append(depth[i] + (depth[i + 1] - depth[i]) * (.5 * (a - c) / den if den else 0))
        out.append("not known" if len(got) < 2 else "upstairs" if got[0] - got[1] >= SIGN else "ground")
    return out

if __name__ == "__main__":
    total = dict(a=0, m1=0, m2=0, cut=0.)
    for f in sys.argv[1:]:
        q, M = face(f); name = f"{q['h']} {q['side']} {q['kind']}"; d = np.load(f)
        print(f"== {name}" + "".join(f", {k} = {d[k]}" for k in ("aim", "union") if k in d.files) + f"; not looked at: {q['gap']:.2f} and {2 * q['gap']:.2f} m deep, ±{STRIP} m")
        cut = [(k, p) for k, p in R.lines(q, "C", cut=R.walls_cut(q)) if not unseen_depth(q, from_face(q, p))]
        both = ("ground", "up"); a, m1, m2 = (score(q, M, both, z) for z in (0., 1., 2.5)); say(f"{name} both floors", a, m1, m2, len(cut) * .1)
        total["a"] += a; total["m1"] += m1; total["m2"] += m2; total["cut"] += len(cut) * .1
        for floor, label in (("ground", "ground"), ("up", "upstairs")):
            say(f"  any line against {label} walls only", score(q, M, (floor,)), score(q, M, (floor,), 1.), score(q, M, (floor,), 2.5), len(cut) * .1)
        tags = floor_of(f, q, M)
        for floor, label in (("ground", "ground"), ("up", "upstairs"), (None, "not known")):
            mine = [x for x, t in zip(M, tags) if t == label]
            r = score(q, mine, (floor,) if floor else both); print(f"  officer's picture, lines called {label}: {len(mine) * .1:.1f} m, right floor {1 - r[2] / r[3] if r[3] else 0:.2f} of them on a wall" + (f", shows {r[0] / max(r[1], 1):.2f} of that floor's wall places" if floor else ""))
        json.dump([dict(look=q["side"], v=round(float(from_face(q, p)), 2), u=round(float(q["u"][k]), 2), floor=t) for (k, p), t in zip(M, tags)], open(f"docs/debate/agents/crane/far_lines_{q['h']}_{q['side']}_{q['kind']}.json", "w"))
        for x in glob.glob(f"{TMP}/late_{os.path.basename(f)}"): os.remove(x)
    if len(sys.argv) > 2: say("== ALL FACES IN ONE PLAN, all inner wall metres", total["a"], total["m1"], total["m2"], total["cut"])
