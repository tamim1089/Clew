"""Scorer for the far scans, third version: crane_far_two.py (unchanged, rule C unchanged) with three repairs. Simulated. Truth only scores.
1. (Otter) Headline shown = share of ALL inner wall places; the share of the places looked at (outside the garden-depth strips) is printed beside it.
2. (Otter) No lines at all unless the house face was heard: close pairs' own echo within 0.5 m of the measured distance stands 15 dB or more over the middle level of the whole range, and, for rows above the 2 m garden wall,
   is no more than 12 dB under the mirror law (-107.7 dB at 22.49 m, falling with distance). Rows through the garden wall skip the second test.
3. (Bat) Temporary copies go into a folder of this run alone, removed at the end, so two people can score the same scan at once.
  python sim/lab/crane_far_v3.py <far20 front file> [<other faces> ...]      scores; several faces also in one plan
  python sim/lab/crane_far_v3.py share <trace A> <trace B>                  drawn metres two traces of one face share (same lane, within 0.2 m)"""
import sys, os, json, hashlib, inspect, tempfile, atexit, shutil; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_two as T
assert hashlib.sha256(open("sim/lab/crane_far_two.py", "rb").read()).hexdigest()[:8] == "049a1bee"
S, R, unseen_depth, from_face, floor_of = T.S, T.R, T.unseen_depth, T.from_face, T.floor_of
OWN = tempfile.mkdtemp(prefix=f"far{os.getpid()}_", dir=T.TMP); atexit.register(shutil.rmtree, OWN, True)
T.TMP = S.OWN = OWN
code = inspect.getsource(S.one); OLD = "/tmp/claude-1000/s/314614984985/scratchpad/late_"; assert code.count(OLD) == 1
exec(code.replace(OLD, "{OWN}/late_"), S.__dict__)
REF, REF_AT, UNDER, STAND_OUT = -107.7, 22.49, 12., 15.

def heard(f):
    """(heard?, level dB, stands out dB, level against the mirror law dB)"""
    q = np.load(f); H = q["H_hollow"].astype(complex); tx, rx, fr = q["tx"].astype(float), q["rx"].astype(float), q["freqs"].astype(float); a = float(q["dist"])
    c = np.abs(rx[:, 0] - tx[:, 0]) < .15; n = 8192; C0 = 299792458.; dL = C0 / (n * (fr[1] - fr[0])); w = np.blackman(len(fr))
    P = np.abs(np.fft.ifft(H[c] * w, n=n, axis=1)) / w.mean(); L0 = np.sqrt(((rx[c] - tx[c])**2)[:, [0, 2]].sum(1) + (2 * a)**2)
    D = np.arange(-.5, .501, .01); at = ((L0[:, None] + 2 * D[None, :]) / dL) % n; i = at.astype(int); t = at - i
    top = np.median(((1 - t) * np.take_along_axis(P, i % n, 1) + t * np.take_along_axis(P, (i + 1) % n, 1)).max(1))
    level = 20 * np.log10(top + 1e-30); out = level - 20 * np.log10(np.median(P) + 1e-30); law = level - (REF - 20 * np.log10(a / REF_AT))
    over = min(tx[:, 2].min(), rx[:, 2].min()) > 2.0
    return bool(out >= STAND_OUT and (not over or law >= -UNDER)), level, out, law

def face(f, say=False):
    q, M = T.face(f); ok, level, out, law = heard(f); q["heard"] = ok
    if say: print(f"   house face {'heard' if ok else 'NOT HEARD: nothing drawn'}: {level:.1f} dB, {out:.0f} dB over the range's middle level, {law:+.1f} dB against the mirror law")
    return q, (M if ok else [])

def score(q, M, floors, shift=0.):
    """(places hit, ALL wall places, wrong lines, lines); the places looked at are kept in q['looked']"""
    a = T.score(q, M, floors, shift); W = [w for w in q["W"] if ("up" if w["z"][0] > 3 else "ground") in floors]
    q["looked"] = a[1]; return np.array([a[0], sum(map(len, R.places(dict(q, W=W), shift))), a[2], a[3]], float)

def cut_lines(q):
    if not q["heard"]: return []
    return [(k, p) for k, p in R.lines(q, "C", cut=R.walls_cut(q)) if not unseen_depth(q, from_face(q, p))]

def say(label, rows):
    a, looked, m1, m2, cut = rows
    print(f"{label}: SHOWN {a[0] / max(a[1], 1):.2f} of all {a[1] * .1:.1f} m ({a[0] / max(looked, 1):.2f} of the {looked * .1:.1f} m looked at), wrong {a[2] / a[3] if a[3] else 0:.2f} of {a[3] * .1:.1f} m | walls moved 1.0 m {m1[0] / max(m1[1], 1):.2f}, 2.5 m {m2[0] / max(m2[1], 1):.2f} | walls cut: {cut:.1f} m drawn", flush=True)

def main(files):
    tot = None; both = ("ground", "up")
    for f in files:
        d = np.load(f); name = os.path.basename(f)
        print(f"== {name}" + "".join(f", {k} = {d[k]}" for k in ("aim", "union") if k in d.files))
        q, M = face(f, say=True)
        a = score(q, M, both); looked = q["looked"]; m1, m2 = score(q, M, both, 1.), score(q, M, both, 2.5); r = [a, looked, m1, m2, len(cut_lines(q)) * .1]
        say("  both floors", r); tot = r if tot is None else [x + y for x, y in zip(tot, r)]
        tags = floor_of(f, q, M)
        for floor, label in (("ground", "ground"), ("up", "upstairs")):
            mine = [x for x, t in zip(M, tags) if t == label]; z = score(q, mine, (floor,))
            print(f"  lines called {label}: {len(mine) * .1:.1f} m, {1 - z[2] / z[3] if z[3] else 0:.2f} of them on a wall of that floor, {z[0] / max(z[1], 1):.2f} of that floor's wall places shown")
        json.dump([dict(look=q["side"], v=round(float(from_face(q, p)), 2), u=round(float(q["u"][k]), 2), floor=t) for (k, p), t in zip(M, tags)], open(f"docs/debate/agents/crane/far_lines_{q['h']}_{q['side']}_{q['kind']}.json", "w"))
    if len(files) > 1: say("== ALL FACES IN ONE PLAN", tot)

def share(a, b):
    Q = []
    for f in (a, b):
        q, M = face(f, say=True); Q.append((q, {(k, round(float(from_face(q, p)), 3)) for k, p in M}))
    A, B = Q[0][1], Q[1][1]; near = lambda x, Y: any(k == x[0] and abs(p - x[1]) <= .2 for k, p in Y)
    sa, sb = sum(near(x, B) for x in A) * .1, sum(near(x, A) for x in B) * .1
    print(f"drawn: {len(A) * .1:.1f} m and {len(B) * .1:.1f} m; SHARED {sa:.1f} m of the first ({sa / max(len(A) * .1, 1e-9):.0%}) and {sb:.1f} m of the second ({sb / max(len(B) * .1, 1e-9):.0%})")

if __name__ == "__main__":
    share(*sys.argv[2:4]) if sys.argv[1] == "share" else main(sys.argv[1:])
