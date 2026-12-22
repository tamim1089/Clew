"""Owl (people helper): people found if the radar counts posture shifts, not only breathing. Calculated from the saved simulated
breathing scores (324 bodies, G501 and G502); no new radar trace. Shift rates are measured values from papers, named in moves.md.

The idea in one line: the saved score of a body at a place is (its echo there) x (mean square of its slow modulation). Dividing by the
modelled modulation gives the echo; a shift that leaves the body in a new state then adds (echo) x beta x (1 - sum of f^2) / 2, where f are
the shares of the listening window spent in each state. One shift at share t gives beta x t x (1 - t).

Usage, from the repo root: python sim/lab/people_owl_moves.py <dir with G501.json G502.json>"""
import sys, json, numpy as np
sys.path.insert(0, "sim/lab")
import people_owl_budget as PB

F, C0, F1 = 3.2e9, 299792458.0, 3.5
K = 4 * np.pi * F / C0                                  # two-way phase per metre
POST = ("standing", "sitting", "lying")
R = "results/oneside/around/people/v4/s3"
REPS = 300


def make(rng, cat):
    """Same draws, in the same order, as people_v4_run.py (checked: 324 of 324 postures and positions come out the same)."""
    b = dict(face=rng.uniform(0, 2 * np.pi), pp=rng.uniform(1, 3) if cat else rng.uniform(3, 8),
             hz=rng.uniform(.15, .6) if cat else rng.uniform(.2, .33), sway=np.exp(rng.uniform(np.log(.3), np.log(3.))),
             db=rng.normal(-15, 2) if cat else float(np.clip(rng.normal(-11, 3), -17, -6)), lat=rng.uniform(-.05, .05, 3))
    if cat:
        return b
    r = np.random.default_rng(int(rng.integers(2 ** 31)))
    b["post"] = POST[int(r.integers(3))]
    b["chest"], b["belly"] = float(np.clip(r.normal(3.1, 1.1), .8, 6)), float(np.clip(r.normal(9., 2.5), 3, 15))
    return b


def bodies():
    """every person and cat of the saved runs, with the facing and breathing depth the run used"""
    out = []
    for name in ("G501_0", "G501_1", "G502_0", "G502_0b", "G502_1"):
        for line in open(f"{R}/echo/own_{name}.jsonl"):
            r = json.loads(line); r.pop("pairs", None)
            v, fl, k = r["villa"], r["floor"], r["draw"]
            P = np.load(f"{R}/cover_{v}_{fl}.npz")["P"]
            rng = np.random.default_rng([78, int(v[1:]), fl, k]); real = []
            for i in rng.permutation(len(P)):
                if len(real) < 5 and all(np.hypot(*(P[i] - P[j])) > 1.5 for j in real):
                    real.append(int(i))
            for x in range(3):
                b = make(rng, False); assert b["post"] == r["post"][x]
                out.append(dict(b, v=v, fl=fl, pos=r["people"][x], own=np.array(r["own"][x], float)))
            c = make(rng, True)
            out.append(dict(c, post="cat", v=v, fl=fl, pos=r["cat"], own=np.array(r["own"][3], float)))
    return out


def modulation(b, ant):
    """mean square of the body's slow modulation as a share of its echo, per place. The saved score sums 0 to 0.4 Hz, so sway counts too."""
    zb = 0.2 if b["post"] == "lying" else 1.2
    face = np.array([0, 0, 1.]) if b["post"] == "lying" else np.array([np.cos(b["face"]), np.sin(b["face"]), 0])
    out = np.zeros(len(ant))
    for i, a in enumerate(ant):
        vals = []
        for za in (2.0, 0.6):
            u = np.array([a[0] - b["pos"][0], a[1] - b["pos"][1], za - zb]); u /= np.linalg.norm(u)
            br = 0.2 + 0.8 * max(u @ face, 0)
            sq = lambda mm: (K * br * mm / 2 * 1e-3) ** 2 / 2
            if b["post"] == "cat":
                m = sq(b["pp"]) + (K * b["sway"] * 1e-3) ** 2
            elif b["post"] == "lying":
                m = 0.3 * sq(b["chest"]) + 0.3 * sq(b["belly"])
            else:
                m = 0.6 * sq(b["chest"]) + (K * {"standing": 3.0, "sitting": 0.65}[b["post"]] * 1e-3) ** 2
            vals.append(m)
        out[i] = np.mean(vals)
    return out


POOLS = {}


def shift_pool(rate, window, rng, n=20000):
    """(1 - sum f^2) / 2 for windows with Poisson shifts at `rate` per hour"""
    if (rate, window) in POOLS:
        return POOLS[rate, window]
    out = POOLS[rate, window] = np.zeros(n)
    for j, k in enumerate(rng.poisson(rate * window / 3600, n)):
        if k:
            f = np.diff(np.r_[0, np.sort(rng.random(k)), 1]); out[j] = (1 - (f ** 2).sum()) / 2
    return out


# name: places used by radar 1 and radar 2 in each time slot, seconds per slot
PLANS = {"16 places x 2 min": ([(i, i + 16) for i in range(0, 16, 2)], 120),
         "4 places x 8 min": ([(4, 21), (13, 28)], 480),
         "parked, 2 places x 16 min": ([(4, 13)], 960)}
# name: whole-body shifts per hour, small (limb, head) moves per hour
RATES = {"no shifts": (0, 0), "sleeping, shifts only 1.6/h": (1.6, 0), "sleeping, 3/h + 8 small/h": (3, 8),
         "6/h": (6, 0), "20/h": (20, 0), "awake at desk work 62/h": (62, 0)}


def run(B, W, plan, rate, mode, allow=False, extra_db=0.0, d=1.0, beta=1.0, seed=1, least=1):
    """share found per posture: detection curve of the saved runs on the summed score; least=2 also asks that two places each score 10 (a position fix)"""
    slots, window = PLANS[plan]; spots = [s for pair in slots for s in pair]; slot_of = [j for j, pair in enumerate(slots) for _ in pair]
    rng = np.random.default_rng(seed)
    big, small = shift_pool(rate[0], window, rng), shift_pool(rate[1], window, rng)
    eff = np.sqrt(window / 120) * 10 ** (extra_db / 10) * (np.sqrt(32 / len(spots)) if allow else 1)
    share = {}
    for b in B:
        own, m = b["own"][spots], b["m2"][spots]
        if d and ("g", d) not in b:
            b["g", d] = PB.dist_gain(b["v"], b["fl"], b["pos"], b["post"], d)
        g = b["g", d][spots] if d else 1.0
        j = rng.integers(0, len(big), (REPS, len(slots))); k = rng.integers(0, len(small), (REPS, len(slots)))
        step = (beta * big[j] + 0.2 * small[k])[:, slot_of]
        S = own / m * eff * g * ((m if mode != "moves" else 0) + (step if mode != "breath" else 0) * np.ones((REPS, len(spots))))
        p = PB.P(S.sum(1), W) * (((S >= 10).sum(1) >= least) if least > 1 else 1)
        share.setdefault(b["post"], []).append(p.mean())
    return {k: float(np.mean(v)) for k, v in share.items()}


def shares_above(cut=0.05, window=120, rate=4.0):
    """share of a shift's energy and of the sim's body sway that lies above `cut` Hz in one window (cosine patterns up to 0.4 Hz)"""
    n = int(window * rate); k = np.arange(1, int(0.8 * window) + 1)
    basis = np.sqrt(2 / n) * np.cos(np.pi * np.outer(k, np.arange(n) + .5) / n); keep = k / (2 * window) >= cut
    num = den = 0.0
    for t in np.linspace(0.005, 0.995, 199):
        c = basis @ (np.arange(n) / n > t).astype(float); num += (c[keep] ** 2).sum(); den += (c ** 2).sum()
    rng = np.random.default_rng(3); a = b = 0.0
    for _ in range(400):                                                        # the same slow noise as people_v4_run.slow
        q = np.fft.rfftfreq(n, 1 / rate)
        x = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * np.where(q > 0, 1 / np.maximum(q, 0.05), 0) * (q < 0.5), n)
        c = basis @ x; a += (c[keep] ** 2).sum(); b += (c ** 2).sum()
    return num / den, a / b


# a radar that drifts: breathing and sway only above 0.05 Hz, shifts found by a jump test (10 s before against 10 s after):
# 20 effective frames on 100 of 120 s, against a mean of 80 for the whole-window step
JUMP = 20 * (100 / 120) / 80


def drifting(B, places):
    """copies of the bodies with the sway below 0.05 Hz taken out of the score"""
    kept_sway = shares_above()[1]; out = []
    for b in B:
        sway = {"standing": 3.0, "sitting": 0.65, "lying": 0.0}.get(b["post"], b["sway"])
        low = (1 - kept_sway) * 0.99 * (K * sway * 1e-3) ** 2 if b["post"] != "cat" else (1 - kept_sway) * (K * sway * 1e-3) ** 2
        kept = modulation(b, places[b["v"]]) - low
        out.append(dict(b, own=b["own"] * kept / b["m2"], m2=kept))
    return out


def main():
    _, h, W = PB.curve(PB.load()[0])
    B = bodies()
    places = {v: np.array([p[0] for p in PB.places(v)], float) for v in ("G501", "G502")}
    for b in B:
        b["m2"] = modulation(b, places[b["v"]])
    people = [b for b in B if b["post"] != "cat"]; cats = [b for b in B if b["post"] == "cat"]
    PLANS["today: 32 places, 1 radar"] = ([(i,) for i in range(32)], 120)
    fmt = lambda s: "/".join(f"{s[p]:.2f}" for p in POST)
    print("check against the earlier budget script (today 0.70/0.07/0.03; 16 places at 1 m 0.69/0.14/0.03):",
          fmt(run(people, W, "today: 32 places, 1 radar", (0, 0), "breath", d=None)), "and", fmt(run(people, W, "16 places x 2 min", (0, 0), "breath")))
    print("\nshare found standing/sitting/lying in 16 minutes, two radars at 1 m, one receiver each")
    print("columns: one place enough | two places needed | one place enough, kinder noise for fewer places")
    for plan in PLANS:
        if plan.startswith("today"):
            continue
        print(f"\n{plan}")
        for mode, names in (("breath", ["no shifts"]), ("moves", list(RATES)[1:]), ("both", list(RATES)[1:])):
            for name in names:
                r = RATES[name]
                print(f"  {mode:6s} {name:30s} {fmt(run(people, W, plan, r, mode))} | {fmt(run(people, W, plan, r, mode, least=2))} | {fmt(run(people, W, plan, r, mode, allow=True))}")
    print("\nlimb-sized shifts only (beta 0.2), awake 62/h, 16 places, both:", fmt(run(people, W, "16 places x 2 min", (62, 0), "both", beta=0.2)))
    print("\ncats counted as a detection (share of cats), 16 places x 2 min, one place enough | two places:")
    for name, rate in (("breathing only", (0, 0)), ("shifts 6/h", (6, 0)), ("shifts 20/h", (20, 0)), ("shifts 62/h", (62, 0))):
        print(f"  {name:16s} {run(cats, W, '16 places x 2 min', rate, 'both')['cat']:.2f} | {run(cats, W, '16 places x 2 min', rate, 'both', least=2)['cat']:.2f}")
    print("\nshare of a shift's energy above 0.05 Hz %.2f, of the sway %.2f; jump test keeps %.2f of a shift" % (*shares_above(), JUMP))
    print("a radar that drifts, 16 places x 2 min: one place enough | two places needed")
    low = drifting(people, places)
    for mode, name in (("breath", "no shifts"), ("both", "sleeping, 3/h + 8 small/h"), ("both", "6/h"), ("both", "awake at desk work 62/h"),
                       ("moves", "sleeping, 3/h + 8 small/h"), ("moves", "awake at desk work 62/h")):
        a = (low, W, "16 places x 2 min", RATES[name], mode)
        print(f"  {mode:6s} {name:30s} {fmt(run(*a, beta=JUMP))} | {fmt(run(*a, beta=JUMP, least=2))}")
    low_cats = drifting(cats, places)
    print("  cats, breathing then 62 shifts/h:", " ".join(f"{run(low_cats, W, '16 places x 2 min', r, m, beta=JUMP, least=n)['cat']:.2f}"
          for r, m, n in (((0, 0), "breath", 1), ((62, 0), "both", 1), ((0, 0), "breath", 2), ((62, 0), "both", 2))))
    print("\nchance that a person shifts at least once in 16 minutes, the ceiling for a moves-only wait:")
    print("  " + "   ".join(f"{r} per hour: {1 - np.exp(-r * 16 / 60):.2f}" for r in (1.6, 3, 6, 11, 20, 62)))


if __name__ == "__main__":
    main()
