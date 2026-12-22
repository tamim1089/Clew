"""Crow: people marks in G503 and G504 for one picture. Simulated. NO SCORE AND NO CLAIM; the claim comes from crow_fair_card.py.
Usage: python crow_picture_card.py <input folder> [work folder]   (same input folder as the fair card, with this file added)
One floor of three people (one standing, one sitting, one lying) per floor of each house, and one cat-only ground floor per house. Writes <work>/people_marks_<villa>.json.
It calls crow_fair_card.card() unchanged; only the houses, the draws and, through the call that starts each program, the floor and the draw number are changed."""
import os, sys, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import crow_fair_card as F
import numpy as np
SEED = 221222          # written 2026-12-22 21:16, before any G503 or G504 people trace
HOUSES, POSTS = ["G503", "G504"], ("standing", "sitting", "lying")


def postures(villa, fl, k):
    """the three postures of draw k, from the same random numbers as people_v4_run.draw4 and SimM.make (they do not depend on the radar)"""
    rng = np.random.default_rng([78, int(villa[1:]), fl, k]); rng.permutation(8); out = []          # 8 = body spots a floor (NSPOT)
    for _ in range(3):
        rng.uniform(0, 2 * np.pi); rng.uniform(3, 8); rng.uniform(.2, .33); rng.uniform(np.log(.3), np.log(3.)); rng.normal(-11, 3); rng.uniform(-.05, .05, 3)
        out.append(POSTS[int(np.random.default_rng(int(rng.integers(2 ** 31))).integers(3))])
    return out


def draw_of(villa, fl):
    """first draw number from SEED on whose three people are one of each posture"""
    k = SEED
    while len(set(postures(villa, fl, k))) < 3: k += 1
    return k


def marks(W, X):
    sys.path[:0] = [f"{X}/sim/lab"]; import people_v3_decide as DE
    for v in HOUSES:
        floors, truth = {}, {}
        for fl, name in enumerate(("ground", "upstairs")):
            out = f"{W}/f{fl}/out"; per, low, cat = [], [], []
            if not os.path.exists(f"{out}/people_{v}.jsonl"): floors[name] = dict(searched=False); continue
            def read(f, person, other):
                r = json.loads(open(f).readline())
                for m, i in zip(r["found"], r["info"]):
                    i = dict(i, **r["full"][len(person) + len(other)]) if "full" in r else i
                    z, x = DE.feat(m, i, r["villa"]); is_p = DE.W[0] + float(np.dot(DE.W[1:], x)) >= DE.KCUT
                    q = dict(at=[round(m[0], 2), round(m[1], 2)], kind="person" if is_p else "low", strength=round(m[2] + r["low"], 1), sure="maybe", r=1.0, height_m=None if z[0] is None else round(z[0], 2))
                    (person if is_p else other).append(q)
                return r
            r = read(f"{out}/people_{v}.jsonl", per, low); truth[name] = dict(people=[dict(at=p, name=s) for p, s in zip(r["people"], r["post"])])
            floors[name] = dict(searched=True, people_searched=True, people=per, low_marks=low)
            if fl == 0 and os.path.exists(f"{out}/cat_{v}.jsonl"):
                a, b = [], []; c = read(f"{out}/cat_{v}.jsonl", a, b); cat = dict(cat_at=c["cat"], marks=a + b)
                floors[name]["cat_only_floor"] = cat
        json.dump(dict(status="simulated", note="one draw, no score, no claim; strength is evidence in log units, a mark needs over 6", seed=SEED, floors=floors, truth=truth), open(f"{W}/people_marks_{v}.json", "w"), indent=1)
        print("marks", v, {n: len(f.get("people", [])) for n, f in floors.items()}, flush=True)


def main(IN, W):
    real = F.subprocess.run; F.HOUSES = HOUSES
    for fl in (0, 1):
        def run(cmd, env=None, fl=fl, **k):
            v = env["VILLA"]; env = dict(env, FLOOR=str(fl), START=str(draw_of(v, fl))); r = real(cmd, env=env, **k)
            p = f"{env.get('OUTDIR', '')}/paths_{v}"
            if fl and cmd[-1].endswith("claude_people_near.py") and os.path.exists(p + "_1.npz"): os.symlink(p + "_1.npz", p + "_0.npz")          # card() looks for _0
            return r
        F.subprocess = type("S", (), dict(run=staticmethod(run), STDOUT=subprocess.STDOUT))
        F.DRAWS = dict(people=1, cat=1) if fl == 0 else dict(people=1)
        F.card(IN, f"{W}/f{fl}")
    marks(W, f"{W}/f0/p4r/frozen_step2b")


if __name__ == "__main__":
    main(os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else "/content/crow_picture"))
