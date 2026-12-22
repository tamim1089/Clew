"""Crow: the fair people test (test 10) on houses nobody has scanned. Simulated. Design and kill lines: docs/debate/agents/crow/fair_test.md.
Card:    python crow_fair_card.py run <input folder> [work folder]     (HOURS=2.9 by default; skips what exists, so it can be started again)
Laptop:  python sim/lab/crow_fair_card.py plan <frozen tree> | score <work folder>/out [houses]
Input folder: p4r_small.tgz, claude_people_near.py, people_v4_run.py, people_v4_sum.py, crow_fair_card.py"""
import os, sys, json, time, glob, subprocess, hashlib, tarfile
HOUSES = [f"G{n}" for n in range(801, 821)]          # fixed order; never scanned, never tuned on
DRAWS = dict(people=12, cat=8, empty=50); T = 120; NEAR = 1.0
FROZEN = dict(                                        # sha256, taken before any near result was home
    **{"p4r_small.tgz": "d83f46d79f3a8b2d48bae7d1631f274000581250d984ed4d342b587892ef65be", "claude_people_near.py": "d54d78392d15bdd992e41043e175b1f4d0cf6233a1dee3ae8763164424c529f6", "people_v4_run.py": "5ce354d134a184a3696867c3b725f722d951f08c1c6dbea308a940c83baf05c9", "people_v4_sum.py": "e557de5a50b1eeb6fcc097a0b1153e58c176f06190d981eff51ffac174c97599"})
LAPTOP = {"sim/lab/people_v3_decide.py": "595559e1b5a4fa602a237d46bd7e68e3330594d85e8d573c5cde5a94010616a0", "sim/lab/people_v3_kind.py": "973026e1b60948f975300a0d3926c7043def7773ebf7edf1ab82a3b4038ab846", "sim/lab/crow_near_score.py": "1c8be923f7311929e5606175d91ec6dc34e22cbe9b09fae09bb4a30eebb2f63c"}
OVERRIDES = "KW KCUT BODY JIT CLEAN MOVE LOWCUT BOOST POSTS PANEL NTONE TOP EDGE_TONES LOW START CHECK ONE OLD_FILES NSPOT ANTS NA NB RAYS DEPTH".split()
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()


def check(folder, table):
    for f, h in table.items():
        got = sha(os.path.join(folder, f)); assert got == h, f"{f} changed since it was frozen: {got}"


def card(IN, W):
    check(IN, FROZEN); os.makedirs(f"{W}/paths", exist_ok=True); os.makedirs(f"{W}/out", exist_ok=True); os.makedirs(f"{W}/new", exist_ok=True)
    X = f"{W}/p4r/frozen_step2b"
    if not os.path.isdir(X): tarfile.open(f"{IN}/p4r_small.tgz").extractall(W)
    assert hashlib.md5(open(f"{X}/sim/walk.py", "rb").read()).hexdigest() == "93fc39bb9b13c67e68c029b1f088c131", "sim/walk.py is not the frozen one"
    for f in ("claude_people_near.py", "people_v4_run.py", "people_v4_sum.py"): open(f"{W}/new/{f}", "wb").write(open(f"{IN}/{f}", "rb").read())
    base = {k: v for k, v in os.environ.items() if k not in OVERRIDES}
    base.update(PYTHONPATH=f"{W}/new:{X}/sim:{X}/sim/lab", HARD="1", NOPEOPLE="1", OMP_NUM_THREADS="2", PLACES="32", FLOOR="0")
    trace = dict(NEAR=str(NEAR), OUTDIR=f"{W}/paths", SHORT_BOUNCES="1", ELEMENT="tr38901", DIFFRACTION="1", FB_DB="20", SPEC_TABLE="134217728", RAY_PASS="0.8", RAYS="8000000", DEPTH="8", MAX_PATHS="2240000", ANTS="1,5", NSPOT="8", NA="1", NB="16")
    detect = dict(P4ROOT=f"{W}/paths", PANEL="one", MOVE="measured", BODY="-11", CAP="9e9", T=str(T))

    def step(v, out, script, extra):
        if os.path.exists(out) and os.path.getsize(out): return True
        part = f"{W}/part.jsonl"; log = f"{W}/{v}_{os.path.basename(out)}.log"
        if os.path.exists(part): os.remove(part)
        with open(log, "w") as fh: ok = subprocess.run([sys.executable, "-W", "ignore", f"{W}/new/{script}"], cwd=X, env=dict(base, VILLA=v, OUT3=part, **extra), stdout=fh, stderr=subprocess.STDOUT).returncode == 0
        if ok and script == "people_v4_sum.py": os.replace(part, out)
        ok = ok and os.path.exists(out)
        print(time.strftime("%T"), v, os.path.basename(out), "ok " + open(log).read().strip().splitlines()[-1][-120:] if ok else "FAILED\n" + open(log).read()[-800:], flush=True); return ok

    budget = float(os.environ.get("HOURS", 2.9)) * 3600; t0 = time.time(); worst = 15 * 60.; done, failed, bad_in_a_row = [], [], 0
    for v in HOUSES:
        if all(os.path.exists(f"{W}/out/{c}_{v}.jsonl") for c in DRAWS): done.append(v); continue
        if time.time() - t0 + worst > budget: print(f"stop: no time for another house ({(time.time() - t0) / 60:.0f} min used, longest house {worst / 60:.0f} min)"); break
        t = time.time()
        ok = step(v, f"{W}/paths/paths_{v}_0.npz", "claude_people_near.py", trace) and all(step(v, f"{W}/out/{c}_{v}.jsonl", "people_v4_sum.py", dict(detect, CASE=c, DRAWS=str(n))) for c, n in DRAWS.items())
        if ok: done.append(v); worst = max(worst if len(done) > 1 else 600., time.time() - t); bad_in_a_row = 0
        else: failed.append(v); bad_in_a_row += 1
        print(f"{v} took {(time.time() - t) / 60:.1f} min; houses done {len(done)}", flush=True)
        if bad_in_a_row == 2: print("two houses failed in a row: stopping"); break
    json.dump(dict(done=done, failed=failed, minutes=round((time.time() - t0) / 60, 1)), open(f"{W}/out/fair_done.json", "w"))
    print("END", len(done), "houses, failed:", failed)


def plan(X):
    """laptop: do the 20 houses build, have 8 body spots, and can every draw place its bodies? No tracing."""
    code = """
import os, sys, json, numpy as np, people_v4_paths as P
S = P.few(P.spots(0)); least = 9
for k in range(12):
    rng = np.random.default_rng([78, int(P.PA.NAME[1:]), 0, k]); real = []
    for i in rng.permutation(len(S)):
        if len(real) < 5 and all(np.hypot(*(S[i] - S[j])) > 1.5 for j in real): real.append(int(i))
    least = min(least, len(real))
print(json.dumps(dict(depth=float(P.D), spots=len(S), least_bodies=least, was=min(P.V.DISTS.values()))))
"""
    for v in HOUSES:
        r = subprocess.run([sys.executable, "-W", "ignore", "-c", code], cwd=X, env=dict(os.environ, VILLA=v, HARD="1", NOPEOPLE="1", FLOOR="0", PYTHONPATH=f"{X}/sim:{X}/sim/lab"), capture_output=True, text=True)
        print(v, r.stdout.strip().splitlines()[-1] if r.returncode == 0 else "FAILED " + r.stderr[-300:])
    for f in FROZEN: print(f, FROZEN[f][:16])


def score(D, houses):
    sys.path[:0] = ["sim/lab"]; check(".", LAPTOP); import numpy as np, crow_near_score as S
    V = [v for v in houses if all(os.path.exists(f"{D}/{c}_{v}.jsonl") for c in DRAWS)]; R = {c: [] for c in DRAWS}
    for v in V:
        S.SIDES.setdefault(v, S.SIDES["G501"])          # same order of the 32 places in every house
        for c in DRAWS: R[c] += S.load(f"{D}/{c}_{v}.jsonl")
    print(f"SIMULATED. {len(V)} whole houses, ground floor, 32 places {NEAR} m from the wall, {T} s each. Ranges: houses drawn again, 3000 times.")
    rng = np.random.default_rng(1); G = rng.integers(0, len(V), (3000, len(V)))
    def ratio(num, den):
        n, d = np.array(num, float), np.array(den, float); b = n[G].sum(1) / np.maximum(d[G].sum(1), 1e-9); lo, hi = np.quantile(b, [.025, .975]); return n.sum() / max(d.sum(), 1e-9), lo, hi
    show = lambda x: f"{x[0]:.2f} [{x[1]:.2f},{x[2]:.2f}]"
    marks = [S.equal(r) for r in R["people"]]; res = {}
    for name, M in (("rule 1 (today)", marks), ("rule 2 ('person' needs two opposite sides)", [[m for m in q if m[2]] for q in marks])):
        B, F = S.score(R["people"], M); found = {p: ratio([sum(b[1] for b in B if b[0] == p and b[2][0] == v) for v in V], [sum(b[0] == p and b[2][0] == v for b in B) for v in V]) for p in S.POSTS}
        false = [sum(f[0] for f, r in zip(F, R["people"]) if r["villa"] == v) for v in V]; true = [sum(b[1] for b in B if b[2][0] == v) for v in V]; floors = [sum(r["villa"] == v for r in R["people"]) for v in V]
        ph = tuple(2 * q for q in ratio(false, floors)); prec = ratio(true, np.add(true, false)); res[name[:6]] = dict(found, false=ph, true=sum(true))
        stand = [sum(b[1] for b in B if b[0] == "standing" and b[2][0] == v) / max(1, sum(b[0] == "standing" and b[2][0] == v for b in B)) for v in V]
        print(f"\n{name}\n  found: " + ", ".join(f"{p} {show(found[p])}" for p in S.POSTS) + f"\n  false 'person' per house (ground x 2) {show(ph)}; of all 'person' marks, share that are a person {show(prec)}\n  standing found, house by house: " + " ".join(f"{v} {s:.2f}" for v, s in zip(V, stand)))
    Bc, Fc = S.score(R["cat"], [S.equal(r) for r in R["cat"]]); cat = ratio([sum(f[1] for f, r in zip(Fc, R["cat"]) if r["villa"] == v) for v in V], [sum(r["villa"] == v for r in R["cat"]) for v in V])
    other = int(Fc[:, 0].sum()); over = sum(r["top"] > S.LIMIT for r in R["empty"])
    print(f"\ncat only, nobody: cat called a person on {show(cat)} of floors; other false 'person' marks {other} on {len(Fc)} floors\nnoise only: {over} of {len(R['empty'])} floors over the limit")
    a, b = res["rule 1"], res["rule 2"]
    print("\nKILL LINES" + ("" if len(V) >= 8 else " (fewer than 8 houses: NO VERDICT, numbers above are not a result)"))
    for text, dead in (("K1 false person over 0.39 per house: a mark may not be called 'person'", a["false"][0] > .39), ("K2 standing found under 0.50: 'finds standing people' is not to be said", a["standing"][0] < .5),
                       ("K3 sitting found under 0.50: never read silence as empty, not a search tool for sitters", a["sitting"][0] < .5), ("K4 cat called person on more than 5 % of cat floors: the word becomes 'person or pet'", cat[0] > .05),
                       ("K5 rule 2: false over 0.2 per house or more than half the true marks lost: rule 2 is dropped", b["false"][0] > .2 or b["true"] < .5 * a["true"])):
        print(f"  {'CROSSED' if dead else 'not crossed'}: {text}")


if __name__ == "__main__":
    mode, arg = sys.argv[1], sys.argv[2]
    if mode == "run": card(os.path.abspath(arg), os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else "/content/crow_fair"))
    elif mode == "plan": plan(os.path.abspath(arg))
    elif mode == "score": score(arg, sys.argv[3].split(",") if len(sys.argv) > 3 else HOUSES)
