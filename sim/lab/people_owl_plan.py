"""Owl: where should the two units stand at 20 m, and for how long? Replayed on Wolf's traced far echoes (12 places, 3 a side at -8, 0, +8 m
from the middle; antenna rows 2.8 and 6 m), new antenna row (listen 12 cm apart, send 48 cm), 10 dBi listen antennas, 25 mW or 2.5 W.
Breathing is irregular (rate CV 0.2, depth CV 0.33); sway as Wolf has it. Time is added as separate 120 s windows without phase.
For sitting and lying people the echo is taken linear in the chest and sway movement (millimetres against a 12 cm wave; checked: under
7 % off), so one path sum per place serves every window. Standing sway is centimetres, so they use the exact echo, one window repeated.
Plain sum at 25 mW (noise decides), tapered at 2.5 W (false marks decide): chosen before the run.
Usage, from the repo root:
  python sim/lab/people_owl_plan.py <geo dir> <folder with slim_*.npz> check                   linear echo against Wolf's exact echo
  python sim/lab/people_owl_plan.py <geo dir> <folder> <out folder> <villa> <noise seed>       run again until DONE, then prints the table"""
import sys, os, time, json
import numpy as np
sys.path.insert(0, "sim/lab")
import wolf_people_far as W, people_owl_still as M, people_owl_newrow as NR

folder = sys.argv[2]
CHECK = sys.argv[3] == "check"
out, villa, seed = ("", "G501", 0) if CHECK else (sys.argv[3], sys.argv[4], int(sys.argv[5]))
S = NR.load(f"{folder}/slim_{villa}.npz")
W.TX, W.RX, W.ANT = NR.TX, NR.RX, NR.OFFSETS
P, F, C0, FC, t, n, B = S["P"], W.F, W.C0, W.FC, W.t, W.n, W.patterns()
PAIRS = [(i, j) for i in W.TX for j in W.RX]
ROWS, GAINS = {0: "2.8 m", 1: "6 m"}, {"25mW": (2, False), "2.5W": (22, True)}          # dB over the traced 25 mW with 8 dBi; taper
NWIN = 4                                                                              # 120 s windows computed per place


def coeffs(st, spot, b):
    """[row, pair, tone] echo per metre of chest wave, and per metre of sway in x and in y (the same parts as wolf_people_far.echo)"""
    np_, po = len(P), b["post"]
    A_ = S["ant"][st]; c = A_[:, :2].mean(0) - P[spot]; c = c / np.linalg.norm(c); e = np.array([-c[1], c[0]])
    fc = np.array([np.cos(b["face"]), np.sin(b["face"])]); face = np.r_[fc, 0.] if po in ("standing", "sitting") else np.array([0, 0, 1.])
    l = b["lat"]
    if po == "lying":
        base, parts = np_, [(np.r_[fc * .15, .35], .3, 0., b["chest"]), (np.r_[-fc * .15, .35], .3, 0., b["belly"]), (np.r_[-fc * .6, .35], .3, 0., 0.), (np.r_[fc * .5, .35], .1, 0., 0.)]
    else:
        g, z = ((1.2, .7, 1.6), (0, -.5, .4)) if po == "standing" else ((.95, .1, 1.3), (-.4, -.75, 0))
        base, parts = 0, [(np.r_[c * r + e * l[j], z[j]], w, g[j] / .95, b["chest"] if j == 0 else 0.) for j, (r, w) in enumerate(((.13, .6), (.08, .3), (.08, .1)))]
    k0 = (st * 2 * np_ + base + spot) * 16; sl = slice(*np.searchsorted(S["key"], [k0, k0 + 16]))
    ant = S["I"][sl, 1].astype(int); u = S["u"][sl].astype(np.float64); u = u / np.linalg.norm(u, axis=1)[:, None]
    wf = (F - 2.4e9) / .2e9
    a = S["a"][sl][:, None] * np.exp(-2j * np.pi * S["tau"][sl][:, None].astype(np.complex128) * (F - FC)) * (S["fac"][sl][:, :1] * (1 - wf) + S["fac"][sl][:, 1:] * wf) * (FC / F)
    br = .2 + .8 * np.maximum(u @ face, 0); k_ = 2 * np.pi * F / C0
    D = np.zeros((3, 2, 16, len(F)), complex)
    one = np.zeros((16, len(ant))); one[ant, np.arange(len(ant))] = 1                     # path -> antenna
    for off, w, gain, mm in parts:
        if not gain and not mm:
            continue
        Ap = a * np.exp(1j * (u @ off)[:, None] * k_)
        S0, Sq, Sx, Sy = one @ Ap, one @ (Ap * br[:, None]), one @ (Ap * u[:, :1]), one @ (Ap * u[:, 1:2])
        for r in (0, 1):
            ii, jj = [i + 8 * r for i, _ in PAIRS], [j + 8 * r for _, j in PAIRS]
            for q, (Sm, scale) in enumerate(((Sq, mm), (Sx, gain), (Sy, gain))):
                D[q, r] += np.sqrt(w) * scale * (S0[ii] * Sm[jj] + Sm[ii] * S0[jj])
    am = 10 ** (-14 / 20) * np.sqrt(4 * np.pi) * F / C0 * 10 ** (b["db"] / 20) * 2 / np.sqrt(n)
    return (D * (1j * k_ * am)).astype(np.complex64)


def motion(rng, b, hz, cv):
    """(chest wave, sway x, sway y) in metres, n looks: the chest wave has Wolf's size and, with cv = 0, his shape"""
    fc = np.array([np.cos(b["face"]), np.sin(b["face"])]); sd = np.array([-fc[1], fc[0]])
    if cv:
        per = (1 / hz) * np.clip(1 + cv * rng.standard_normal(200), .4, 1.8); amp = np.clip(1 + .33 * rng.standard_normal(200), .3, 2)
        start = np.cumsum(per) - per; sh = rng.random() * per[0]; k = np.searchsorted(start, t + sh, side="right") - 1
        x = amp[k] * np.sin(2 * np.pi * (t + sh - start[k]) / per[k])
        wave = x / np.sqrt((x ** 2).mean()) / np.sqrt(2) / 2 * 1e-3
    else:
        wave = np.sin(2 * np.pi * hz * t + rng.uniform(0, 6.28)) / 2 * 1e-3
    sw = (W.slow(rng, B)[:, None] * b["rms"][0] * fc + W.slow(rng, B)[:, None] * b["rms"][1] * sd) * 1e-3
    return wave, sw[:, 0], sw[:, 1]


def bent(rng, hz, cv=.2):
    """a time axis on which a steady sine of rate hz breathes irregularly: each breath its own length"""
    per = (1 / hz) * np.clip(1 + cv * rng.standard_normal(200), .4, 1.8)
    start = np.cumsum(per) - per
    s = t + rng.random() * per[0]
    k = np.searchsorted(start, s, side="right") - 1
    return (k + (s - start[k]) / per[k]) / hz


def exact(st, spot, b):
    """one window with Wolf's own echo (needed for standing people, whose sway is not small), breathing bent"""
    W.t = bent(np.random.default_rng([b["seed"], st, spot, 3]), b["hz"])
    y = W.echo(S, st, spot, b, B)
    W.t = t
    return y


def signal(D, mo):
    """[pattern, row, pair, tone] of one window"""
    pats = np.stack([B @ x.astype(np.float32) for x in mo])                                  # [3, K]
    return np.einsum("qk,qrpf->krpf", pats.astype(np.complex64), D, optimize=True)


bodies = {}
for j, post in enumerate(W.POSTS):
    rng = np.random.default_rng([11, j])
    for d in range(3):
        for spot in range(len(P)):
            bodies[f"{post}_{d}_{spot}"] = (W.body(rng, post), spot)

if CHECK:
    errs = []
    for key in ("sitting_0_0", "lying_0_3", "standing_1_5"):
        b, spot = bodies[key]
        for st in (1, 7):
            exact = W.echo(S, st, spot, b, B)
            rng = np.random.default_rng([b["seed"], st, spot])                             # Wolf's own draws, in his order
            hz = b["hz"] * (1 + .03 * rng.standard_normal())
            lin = signal(coeffs(st, spot, b), motion(rng, b, hz, 0))
            errs.append((key, st, np.linalg.norm(lin - exact) / np.linalg.norm(exact), 20 * np.log10(np.linalg.norm(lin) / np.linalg.norm(exact))))
    for key, st, e, db in errs:
        print(f"CHECK | {key:13s} place {st} | linear echo differs {e * 100:4.1f} % | energy {db:+.2f} dB")
    sys.exit()

D_ = float(max(P[:, 1].max() + .8, 11))
gx, gy = np.meshgrid(np.arange(.3, 15, .6), np.arange(.3, D_, .6)); CELLS = np.c_[gx.ravel(), gy.ravel(), np.ones(gx.size)]
ham = lambda u: .54 + .46 * np.cos(np.pi * u)
V = (W.ANT[W.TX][:, None] + W.ANT[W.RX][None, :]).ravel()
TAPER = (ham(V / np.abs(V).max() / 1.05)[:, None] * ham((F - F.mean()) / (np.ptp(F) / 2 * 1.05))[None, :]).ravel()


def steer(st, row, taper):
    r = np.linalg.norm(CELLS[:, None] - S["ant"][st][None], axis=2) + 0.25
    R = np.array([r[:, i + 8 * row] + r[:, j + 8 * row] for i, j in PAIRS])
    a = np.exp(2j * np.pi / C0 * F[None, :, None] * R[:, None, :]).reshape(16 * len(F), -1)
    if taper:
        a = a * TAPER[:, None]
    return (a / np.linalg.norm(a, axis=0)).astype(np.complex64)


A = {(st, row, tp): steer(st, row, tp) for st in range(12) for row in ROWS for _, tp in set(GAINS.values())}
NOISE = W.SIG1 * np.sqrt(2) * np.sqrt(1e-6 / 0.025)
_lv = {}


def level(nw):
    if nw not in _lv:
        f = f"{out}/levels.json"
        known = json.load(open(f)) if os.path.exists(f) else {}
        if str(nw) not in known:
            known[str(nw)] = float(M.level_at(*M.null_samples([(120, list(range(nw)), False)], (), 9000), 6.9e-8)[0])
            json.dump(known, open(f, "w"))
        _lv[nw] = known[str(nw)]
    return _lv[nw]


def stat(L):
    return M.lse(L, 0) - np.log(len(M.RATES))


def marks(st, lv, keep=None):
    left, got = st.copy(), []
    while len(got) < 8 and left.max() > lv:
        i = int(left.argmax()); q = CELLS[i, :2]; near = np.hypot(*(CELLS[:, :2] - q).T) < 1.5
        if keep is None or keep(near):
            got.append((q, float(left[i])))
        left[near] = -1e9
    return got


# places: front 0 1 2, back 3 4 5, west 6 7 8, east 9 10 11 (middle of each side: 1 4 7 10). One tuple = (place, 120 s windows)
EVEN = [(1, 2), (4, 2), (7, 2), (10, 2)]
PLANS = {
    # two units, 8 minutes (8 unit-windows)
    "2u8 four sides, middles": EVEN,
    "2u8 front and back": [(1, 4), (4, 4)],
    "2u8 west and east": [(7, 4), (10, 4)],
    "2u8 front and west": [(1, 4), (7, 4)],
    "2u8 back and east": [(4, 4), (10, 4)],
    "2u8 one side front, both ends": [(0, 4), (2, 4)],
    "2u8 one side west, both ends": [(6, 4), (8, 4)],
    "2u8 eight ends, short": [(s, 1) for s in (0, 2, 3, 5, 6, 8, 9, 11)],
    # stop time, two units
    "2u2 four middles... front and west": [(1, 1), (7, 1)],
    "2u4 four sides, one window": [(1, 1), (4, 1), (7, 1), (10, 1)],
    "2u16 four sides": [(1, 4), (4, 4), (7, 4), (10, 4)],
    # one unit, 8 minutes (4 unit-windows)
    "1u8 four sides, one window": [(1, 1), (4, 1), (7, 1), (10, 1)],
    "1u8 front left end": [(0, 4)], "1u8 front middle": [(1, 4)], "1u8 front right end": [(2, 4)],
    "1u8 west left end": [(6, 4)], "1u8 west middle": [(7, 4)], "1u8 west right end": [(8, 4)],
    "1u8 back middle": [(4, 4)], "1u8 east middle": [(10, 4)],
    "1u2 west middle": [(7, 1)], "1u16 four sides": [(1, 2), (4, 2), (7, 2), (10, 2)],
    # the most these places can give: all twelve, 8 minutes each
    "bound: all 12 places x 4": [(s, 4) for s in range(12)],
}

got = {}
store = f"{out}/plan_{villa}_{seed}.json"
if os.path.exists(store):
    got = json.load(open(store))
t0 = time.time()
for key, (b, spot) in bodies.items():
    if key in got:
        continue
    if time.time() - t0 > 45:
        break
    rng = np.random.default_rng([seed, len(villa), sum(map(ord, key))])
    E = {}
    for st in range(12):
        standing = b["post"] == "standing"
        D = exact(st, spot, dict(b, seed=b["seed"] + 7919 * seed)) if standing else coeffs(st, spot, b)
        for w in range(NWIN):
            mrng = np.random.default_rng([b["seed"], st, spot, w, seed])
            sig = D if standing else signal(D, motion(mrng, b, b["hz"] * (1 + .03 * mrng.standard_normal()), .2))        # standing: one window's sway, fresh noise each window
            for row in ROWS:
                y = sig[:, row].reshape(len(B), -1)
                noise = M.noise(rng, len(B), y.shape[1])                                     # one noise draw, both powers
                for g, (gdb, tp) in GAINS.items():
                    z = y * np.complex64(10 ** (gdb / 20) / NOISE) + noise
                    E[st, row, w, g] = M.mix(M.raw((z @ A[st, row, tp]).astype(np.complex64), 120)).astype(np.float32)
    res = {}
    for row in ROWS:
        for g in GAINS:
            add = lambda places: sum(E[st, row, w, g] for st, k in places for w in range(k))
            put = lambda name, ms: res.__setitem__(f"{name}|{ROWS[row]}|{g}", [[round(float(np.hypot(*(q - P[spot][:2]))), 2), round(v, 1)] for q, v in ms])
            for name, places in PLANS.items():
                put(name, marks(stat(add(places)), level(sum(k for _, k in places))))
            # first round at the four middles, then two more windows at the two places that showed most
            first = {st: float(stat(E[st, row, 0, g]).max()) for st in (1, 4, 7, 10)}
            best = sorted(first, key=first.get)[-2:]
            more = [(st, 3 if st in best else 1) for st in (1, 4, 7, 10)]
            put("2u8 look, then stay at the two best", marks(stat(add(more)), level(8)))
            # a mark counts only if each unit's own two places show it too
            u1, u2 = stat(add(EVEN[::2])), stat(add(EVEN[1::2]))
            for name, lv in (("2u8 four sides, both units must pass", level(4)), ("2u8 four sides, both units some sign", 0.0)):
                put(name, marks(stat(add(EVEN)), level(8), keep=lambda near, a=lv: u1[near].max() > a and u2[near].max() > a))
    for g in GAINS:                                                                          # both rows on one unit, half the time at each height
        L = sum(E[st, row, w, g] for st, k in EVEN for row in ROWS for w in range(k // 2))
        res[f"2u8 four sides, half the time at each height|both|{g}"] = [[round(float(np.hypot(*(q - P[spot][:2]))), 2), round(v, 1)] for q, v in marks(stat(L), level(8))]
    got[key] = res
    json.dump(got, open(store, "w"))
print(f"{len(got)} of {len(bodies)} replayed in {time.time() - t0:.0f} s, levels {({k: round(v, 1) for k, v in _lv.items()})}", flush=True)
if len(got) == len(bodies):
    names = list(next(iter(got.values())))
    for name in names:
        line = []
        for post in W.POSTS:
            tr = [v[name] for k, v in got.items() if k.startswith(post)]
            right = np.mean([bool(m) and m[0][0] <= 2.5 for m in tr]); false = np.mean([sum(d > 2.5 for d, _ in m) for m in tr])
            line.append(f"{post} {right:.2f} / {false:.1f}")
        print(f"PLAN | {villa} seed {seed} | {name} | " + " | ".join(line))
    print("DONE")
