"""Owl (people helper): found of 100 for people who sit or lie still, every way we have, one scoring code. Calculated from the saved
simulated echoes of 324 bodies (G501, G502). No new radar trace.

The score is a one-pixel copy of the detector's own rule (people_v3.py: cosine patterns up to 0.4 Hz, weights per breathing rate, a mix of
six strengths, "not seen from here" 0.6). The level is set so that it finds what the saved runs found (88 of 324, 32 places x 120 s). Every
other row is held to the same per-spot chance of a false alarm on noise, computed by importance sampling. The 3x3 pooling, the person or cat
step and the ghosts of real echoes are not copied.

Usage, from the repo root:  slot.sh python sim/lab/people_owl_still.py <dir with G501.json G502.json> <out dir> cal | row <name> [...]"""
import sys, json, time
import numpy as np
from scipy.fft import dct
from scipy.special import i0e
sys.path.insert(0, "sim/lab")
import people_owl_budget as PB, people_owl_moves as OM

FS, FMAX = 4.0, 0.4
RATES = np.arange(0.20, 0.335, 0.0133)
EG = np.array([4, 10, 25, 63, 160, 1000.0])
PI0 = 0.6
TRIALS = 60
POSTS = ("standing", "sitting", "lying")
_W, _H, _P = {}, {}, {}


def K_of(T):
    return int(np.ceil(2 * FMAX * T - 1e-9))


def pat(x, K):
    """cosine patterns 1..K of the last axis (the rows of the detector's basis)"""
    return dct(x, type=2, norm="ortho", axis=-1)[..., 1:K + 1]


def slow(rng, m, n):
    q = np.fft.rfftfreq(n, 1 / FS)
    x = np.fft.irfft(np.fft.rfft(rng.standard_normal((m, n))) * np.where(q > 0, 1 / np.maximum(q, 0.05), 0) * (q < 0.5), n)
    x -= x.mean(1, keepdims=True)
    return x / np.sqrt((x ** 2).mean(1, keepdims=True))


def breath(rng, hz, m, n):
    t = np.arange(n) / FS
    g, ph = rng.standard_normal((m, 1)), rng.uniform(0, 2 * np.pi, (m, 1))
    return np.sqrt(2) * np.sin(2 * np.pi * hz * t * (1 + 0.03 * g) + ph)


def shares(T, draws=200):
    """expected share of a breathing person's movement in each pattern, one row per rate (half breathing, half slow noise, as in the detector)"""
    if T not in _P:
        n, K = int(T * FS), K_of(T)
        out = []
        for f in RATES:
            rng = np.random.default_rng(3)
            p = 0
            for x in (breath(rng, f, draws, n), slow(rng, draws, n)):
                x = x - x.mean(1, keepdims=True)
                x /= np.linalg.norm(x, axis=1, keepdims=True)
                p = p + 0.5 * (pat(x, K) ** 2).mean(0)
            out.append(p)
        _P[T] = np.array(out)
    return _P[T]


def weights(T):
    """W [rate x strength, K] and the constant of each, as in people_v3.shares"""
    if T not in _W:
        p = shares(T)[:, None, :]
        e = EG[None, :, None]
        _W[T] = ((2 * e * p / (1 + 2 * e * p)).reshape(len(RATES) * len(EG), -1).astype(np.float32),
                 (-0.5 * np.log1p(2 * e * p).sum(-1)).reshape(-1).astype(np.float32))
    return _W[T]


def lse(x, axis):
    m = x.max(axis, keepdims=True)
    return (m + np.log(np.exp(x - m).sum(axis, keepdims=True))).squeeze(axis)


def raw(c, T):
    """log likelihood ratio [rate, strength, N] of one body seen with patterns c [K, N] against noise of power 1"""
    W, cst = weights(T)
    A = (c.real ** 2 + c.imag ** 2).astype(np.float32)
    q = c * c
    x = 0.5 * np.hypot(W @ q.real.astype(np.float32), W @ q.imag.astype(np.float32))
    return (0.5 * (W @ A) + x + np.log(i0e(x)) + cst[:, None]).reshape(len(RATES), len(EG), -1)


def mix(l, pi=PI0):
    """one place: seen with a strength of EG, or not seen. l [..., strength, N] -> [..., N]"""
    m = lse(l, -2) - np.log(l.shape[-2])
    return np.logaddexp(m + np.log(1 - pi), np.log(pi)) if pi else m


def step_patterns(T, times):
    """unit patterns of a step at each time (s) in a window of T seconds"""
    n, K = int(T * FS), K_of(T)
    h = pat((np.arange(n)[None, :] >= (np.asarray(times) * FS)[:, None]).astype(float), K)
    return h / np.linalg.norm(h, axis=1, keepdims=True)


def step_table(T):
    """patterns of a step at every sample, for drawing bodies that move"""
    if T not in _H:
        n = int(T * FS)
        _H[T] = pat((np.arange(n)[None, :] >= np.arange(n)[:, None]).astype(float), K_of(T))
    return _H[T]


def template_l(c, g, pi=PI0):
    """one known pattern g [K] (or [K, N]), unknown complex size: log likelihood ratio per column of c [K, N]"""
    r = np.abs((g[:, None] * c).sum(0) if g.ndim == 1 else (g * c).sum(0)) ** 2
    l = r[None, :] * (EG / (1 + EG))[:, None] - np.log1p(EG)[:, None]
    return mix(l, pi)


def noise(rng, K, N):
    return ((rng.standard_normal((K, N), dtype=np.float32) + 1j * rng.standard_normal((K, N), dtype=np.float32)) / np.float32(np.sqrt(2)))


# ---------------------------------------------------------------- bodies

def bodies():
    B = OM.bodies()
    assert len(B) == 432 and all(B[i]["post"] == "cat" for i in range(3, 432, 4))
    for i, b in enumerate(B):
        b["floor_id"] = i // 4                                          # three people and the cat of one saved floor
    places = {v: np.array([p[0] for p in PB.places(v)], float) for v in ("G501", "G502")}
    for b in B:
        m = OM.modulation(b, places[b["v"]])
        sway = {"standing": 3.0, "sitting": 0.65, "lying": 0.0}.get(b["post"], b.get("sway", 0.0))
        b["msw"] = np.full(32, (OM.K * sway * 1e-3) ** 2)
        b["mbr"] = np.maximum(m - b["msw"], 0)
        b["amp"] = b["own"] / (480 * (b["mbr"] + b["msw"]))            # echo per sample
        b["near"] = PB.dist_gain(b["v"], b["fl"], b["pos"], b["post"], 1.0)
    return B


def draw(rng, b, T, places, m, gain, rates=(0, 0), event=None, keyed=0.0):
    """patterns [K, places, trials] of body b in one window, noise included. rates: whole-body and small moves per hour.
    event: (time s, size beta) a move at a known moment. keyed: how alike the learned rhythm is (returns the learned patterns too)."""
    n, K = int(T * FS), K_of(T)
    br, sw = pat(breath(rng, b["hz"], m, n), K), pat(slow(rng, m, n), K)          # [trials, K]
    P = len(places)
    amp = np.sqrt(b["amp"][places] * gain[places])
    s = (br.T[:, None, :] * np.sqrt(b["mbr"][places])[None, :, None] + sw.T[:, None, :] * np.sqrt(b["msw"][places])[None, :, None])
    s = s * np.exp(2j * np.pi * rng.random((P, m)))[None]                         # [K, places, trials]
    H = step_table(T)
    moves = []
    for rate, beta in zip(rates, (1.0, 0.2)):
        for j, k in enumerate(rng.poisson(rate * T / 3600, m)):
            if k:
                moves.append((j, np.sort(rng.integers(0, n, k)), beta))
    if event is not None:
        t0, beta = event
        for j in range(m):
            moves.append((j, np.array([min(int((t0 + rng.uniform(2, 20)) * FS), n - 1)]), beta))
    for j, at, beta in moves:
        ph = np.exp(2j * np.pi * rng.random((len(at) + 1, P))) * np.sqrt(beta / 2)
        s[:, :, j] += H[at].T @ np.diff(ph, axis=0)
    c = s * amp[None, :, None] + noise(rng, K, P * m).reshape(K, P, m)
    if keyed:
        other = rng.standard_normal((m, K))
        g = br / np.linalg.norm(br, axis=1, keepdims=True)
        other -= (other * g).sum(1, keepdims=True) * g
        other /= np.linalg.norm(other, axis=1, keepdims=True)
        return c.astype(np.complex64), (keyed * g + np.sqrt(1 - keyed ** 2) * other).T     # [K, trials]
    return c.astype(np.complex64), None


# ---------------------------------------------------------------- the statistic

SHIFT_PRIOR = 0.2
KNOCK_T, KNOCK_AT = 90, 30


def evidence(win, use):
    """win: list of (T, c [K, places, trials], key patterns or None, is_knock). Returns {part: log likelihood ratio [trials]}."""
    m = win[0][1].shape[2]
    L = np.zeros((len(RATES), m))
    shift, key, knock = np.zeros(m), np.zeros(m), np.zeros(m)
    for T, c, g, is_knock in win:
        K, P, _ = c.shape
        flat = c.reshape(K, P * m)
        L += mix(raw(flat, T)).reshape(len(RATES), P, m).sum(1)
        if "shift" in use:
            S = step_patterns(T, (np.arange(8) + 0.5) / 8 * T)
            z = np.array([template_l(flat, s).reshape(P, m).sum(0) for s in S])
            shift += np.logaddexp(np.log(1 - SHIFT_PRIOR), np.log(SHIFT_PRIOR) + lse(z, 0) - np.log(len(S)))
        if "key" in use and g is not None:
            gg = np.broadcast_to(g[:, None, :], (K, P, m)).reshape(K, P * m)
            key += template_l(flat, gg).reshape(P, m).sum(0)
        if "knock" in use and is_knock:
            S = step_patterns(T, KNOCK_AT + np.array([3.0, 8.0, 15.0]))
            z = np.array([template_l(flat, s).reshape(P, m).sum(0) for s in S])
            knock = lse(z, 0) - np.log(len(S))
    parts = {"breath": lse(L, 0) - np.log(len(RATES))}
    for name, v in (("shift", shift), ("key", key), ("knock", knock)):
        if name in use:
            parts[name] = v
    return parts


def statistic(parts):
    """any one part, or several together (all sums of parts, equally weighted)"""
    names = list(parts)
    sums = [sum(parts[n] for j, n in enumerate(names) if k >> j & 1) for k in range(1, 2 ** len(names))]
    return lse(np.array(sums), 0) - np.log(len(sums))


# ---------------------------------------------------------------- the level for a given false alarm chance

def null_samples(plan, use, M, seed=5):
    """statistic and weight of M draws of the detector's own body kinds (weak and strong, often not seen), each weighed back to noise alone.
    plan: list of (T, places, is_knock). P(noise passes level) = sum of weights above level / M."""
    rng = np.random.default_rng(seed)
    kinds = [("breath", s, pi) for s, pi in ((0.1, 0.0), (0.3, 0.3), (1.0, 0.6), (3.0, 0.8), (1.0, 0.95))]
    kinds += [(n, s, pi) for n in ("shift", "key", "knock") if n in use for s, pi in ((1.0, 0.5), (3.0, 0.8))]
    names = np.array([k[0] for k in kinds]); scale = np.array([k[1] for k in kinds]); unseen = np.array([k[2] for k in kinds])
    Ts, Ws = [], []
    block = 250
    for _ in range(int(np.ceil(M / block))):
        kind = rng.integers(len(kinds), size=block)
        f = rng.integers(len(RATES), size=block)
        win = []
        for T, places, is_knock in plan:
            K, P, n = K_of(T), len(places), int(T * FS)
            c = noise(rng, K, P * block).reshape(K, P, block)
            key = None
            if "key" in use:
                br = pat(breath(rng, rng.uniform(.2, .33), block, n), K)
                key = (br / np.linalg.norm(br, axis=1, keepdims=True)).T
            seen = rng.random((P, block)) >= unseen[kind][None, :]
            e = scale[kind][None, :] * EG[rng.integers(len(EG), size=(P, block))] * seen
            phase = np.exp(2j * np.pi * rng.random((P, block)))
            isb = names[kind] == "breath"
            amp = np.sqrt(shares(T)[f].T[:, None, :] * e[None, :, :])
            sig = amp * rng.standard_normal((K, P, block)) * phase[None] * isb[None, None, :]
            a = np.sqrt(e / 2) * (rng.standard_normal((P, block)) + 1j * rng.standard_normal((P, block)))
            if "shift" in use:
                S = step_patterns(T, (np.arange(8) + 0.5) / 8 * T)
                on = (names[kind] == "shift") & (rng.random(block) < SHIFT_PRIOR)
                sig += S[rng.integers(8, size=block)].T[:, None, :] * (a * on[None, :])[None]
            if "key" in use:
                sig += key[:, None, :] * (a * (names[kind] == "key")[None, :])[None]
            if "knock" in use and is_knock:
                S = step_patterns(T, KNOCK_AT + np.array([3.0, 8.0, 15.0]))
                sig += S[rng.integers(3, size=block)].T[:, None, :] * (a * (names[kind] == "knock")[None, :])[None]
            win.append((T, (c + sig).astype(np.complex64), key, is_knock))
        parts = evidence(win, use)
        lr = lse(np.array([parts_under(parts, name, s, pi, win) for name, s, pi in kinds]), 0) - np.log(len(kinds))
        Ts.append(statistic(parts))
        Ws.append(np.exp(-lr))
    return np.concatenate(Ts), np.concatenate(Ws)


def level_at(T, W, alpha):
    o = np.argsort(-T)
    cum = np.cumsum(W[o]) / len(T)
    i = min(int(np.searchsorted(cum, alpha)), len(T) - 1)
    return float(T[o][i]), i


def alpha_at(T, W, level):
    over = T > level
    a = float(W[over].sum() / len(T))
    se = float(np.sqrt(max((W[over] ** 2).sum() / len(T) - a * a, 0) / len(T)))
    return a, se, int(over.sum())


def parts_under(parts, name, s, pi, win):
    """log likelihood ratio of the data under one proposal kind (needed to weigh a draw back to noise)"""
    m = win[0][1].shape[2]
    if name == "breath":
        L = np.zeros((len(RATES), m))
        for T, c, g, is_knock in win:
            K, P, _ = c.shape
            L += mix(raw_scaled(c.reshape(K, P * m), T, s), pi).reshape(len(RATES), P, m).sum(1)
        return lse(L, 0) - np.log(len(RATES))
    out = np.zeros(m)
    for T, c, g, is_knock in win:
        K, P, _ = c.shape
        flat = c.reshape(K, P * m)
        e = s * EG

        def tl(gg):
            r = np.abs((gg * flat).sum(0)) ** 2
            return mix(r[None, :] * (e / (1 + e))[:, None] - np.log1p(e)[:, None], pi).reshape(P, m).sum(0)
        if name == "key":
            out += tl(np.broadcast_to(g[:, None, :], (K, P, m)).reshape(K, P * m))
        else:
            if name == "knock" and not is_knock:
                continue
            times = (np.arange(8) + 0.5) / 8 * T if name == "shift" else KNOCK_AT + np.array([3.0, 8.0, 15.0])
            S = step_patterns(T, times)
            z = lse(np.array([tl(t[:, None]) for t in S]), 0) - np.log(len(S))
            out = out + (np.logaddexp(np.log(1 - SHIFT_PRIOR), np.log(SHIFT_PRIOR) + z) if name == "shift" else z)
    return out


def raw_scaled(c, T, s):
    """raw() with every strength multiplied by s"""
    key = (T, "s", s)
    if key not in _W:
        p = shares(T)[:, None, :]
        e = s * EG[None, :, None]
        _W[key] = ((2 * e * p / (1 + 2 * e * p)).reshape(len(RATES) * len(EG), -1).astype(np.float32),
                   (-0.5 * np.log1p(2 * e * p).sum(-1)).reshape(-1).astype(np.float32))
    W, cst = _W[key]
    q = c * c
    x = 0.5 * np.hypot(W @ q.real.astype(np.float32), W @ q.imag.astype(np.float32))
    return (0.5 * (W @ (c.real ** 2 + c.imag ** 2).astype(np.float32)) + x + np.log(i0e(x)) + cst[:, None]).reshape(len(RATES), len(EG), -1)


# ---------------------------------------------------------------- plans and rows

def two_radars(k, T):
    """k places, evenly spread, two at a time (opposite places of the list together)"""
    spots = {16: list(range(0, 32, 2)), 32: list(range(32))}[k]
    return [(T, [spots[i], spots[i + k // 2]], False) for i in range(k // 2)]


BASE = dict(plan="16x120", near=False, db=0.0, use=(), rounds=False, knock=False)
ROWS = {
    "base": {},
    "1 m": dict(near=True),
    "8 receivers": dict(db=9.03),
    "4 min a place": dict(plan="16x240"),
    "32 places": dict(plan="32x120"),
    "two rounds": dict(rounds=True),
    "shift detector": dict(use=("shift",)),
    "known rhythm": dict(use=("key",)),
    "knock": dict(knock=True, use=("knock",)),
    "T1 1 m + shift": dict(near=True, use=("shift",)),
    "T2 + 8 receivers": dict(near=True, db=9.03, use=("shift",)),
    "T3 + two rounds": dict(near=True, db=9.03, use=("shift",), rounds=True),
    "T4 + rhythm": dict(near=True, db=9.03, use=("shift", "key"), rounds=True),
    "T5 + knock": dict(near=True, db=9.03, use=("shift", "knock"), rounds=True, knock=True),
}
COLS = {"sits frozen": ("sitting", (0, 0)), "sits ordinary": ("sitting", (9.6, 0)),
        "lies frozen": ("lying", (0, 0)), "lies asleep": ("lying", (3, 8)),
        "sits at desk": ("sitting", (62, 0)), "standing": ("standing", (0, 0))}
KNOCK_PLACES = [4, 13]


def plan_of(cfg):
    k, T = cfg["plan"].split("x")
    return two_radars(int(k), int(T))


def run_row(cfg, B, alpha, out, cols, movesel):
    use = cfg["use"]
    base_plan = two_radars(32, 60) if cfg["rounds"] else plan_of(cfg)
    knock_win = [(KNOCK_T, KNOCK_PLACES, True)] if cfg["knock"] else []
    null_plan = base_plan + ([(480, [4, 13], False), (480, [21, 28], False)] if cfg["rounds"] else []) + knock_win
    T, W = null_samples(null_plan, use, 6000 if cfg["rounds"] else 9000)
    level, n_above = level_at(T, W, alpha)
    res = {"level": round(level, 2), "draws above": n_above}
    print("level", res["level"], "draws above", n_above, f"{time.time() - out['t0']:.0f} s", flush=True)
    moves = {"none": None, "whole": 1.0, "small": 0.2} if cfg["knock"] else {"none": None}
    for col, (post, rates) in [(k, v) for i, (k, v) in enumerate(COLS.items()) if i in cols]:
        for mname, beta in moves.items():
            if mname not in movesel:
                continue
            res[col + " / " + mname] = round(found(cfg, B, level, post, rates, beta), 3)
            print(col, mname, res[col + " / " + mname], f"{time.time() - out['t0']:.0f} s", flush=True)
    return res


def found(cfg, B, level, post, rates, beta, seed=11):
    """share found of the bodies of one posture"""
    use = cfg["use"]
    rng = np.random.default_rng(seed)
    m = TRIALS if not cfg["rounds"] else 30
    keyed = 0.9 if "key" in use else 0.0
    hit = []
    floors = {}
    for b in B:
        floors.setdefault(b["floor_id"], []).append(b)

    def gain(b):
        return (b["near"] if cfg["near"] else np.ones(32)) * 10 ** (cfg["db"] / 10)

    def windows(b, plan, r):
        return [(T, *draw(r, b, T, p, m, gain(b), rates=rates, keyed=keyed), k) for T, p, k in plan]

    def knock_window(b, r):
        ev = None if beta is None else (KNOCK_AT, beta)
        return [(KNOCK_T, *draw(r, b, KNOCK_T, KNOCK_PLACES, m, gain(b), rates=rates, event=ev, keyed=keyed), True)]

    if not cfg["rounds"]:
        plan = plan_of(cfg)
        for b in B:
            if b["post"] != post:
                continue
            r = np.random.default_rng([seed, b["floor_id"], int(round(1000 * b["pos"][0]))])
            win = windows(b, plan, r)
            if cfg["knock"]:
                win += knock_window(b, r)
            hit.append((statistic(evidence(win, use)) > level).mean())
        return float(np.mean(hit))
    r1_plan = two_radars(32, 60)
    for key, people in floors.items():
        if not any(b["post"] == post for b in people):
            continue
        r = np.random.default_rng([seed, key])
        wins = [windows(b, r1_plan, r) for b in people]
        score = np.array([statistic(evidence(w, use)) for w in wins])                       # [bodies, trials]
        best = []
        for w in wins:
            per = np.concatenate([mix(raw(c.reshape(c.shape[0], -1), T)).max(0).reshape(c.shape[1], m) for T, c, g, k in w])
            order = [p for T, pl, k in r1_plan for p in pl]
            best.append(np.array(order)[np.argsort(-per, axis=0)[:4]])                       # [4, trials]
        picks = []
        for j in range(m):
            cand = [i for i in np.argsort(-score[:, j]) if score[i, j] < level + 8][:3]
            chosen = []
            for depth in range(4):
                for i in cand:
                    p = int(best[i][depth, j])
                    if p not in chosen and len(chosen) < 4:
                        chosen.append(p)
            for p in (4, 13, 21, 28):
                if len(chosen) < 4 and p not in chosen:
                    chosen.append(p)
            picks.append(chosen)
        for bi, b in enumerate(people):
            if b["post"] != post:
                continue
            win2 = []
            gn = gain(b)
            br_places = np.array(picks).T                                                    # [4, trials]
            for slot in (0, 1):
                cols = [draw_places(r, b, 480, br_places[2 * slot:2 * slot + 2], gn, rates, keyed)]
                win2.append((480, cols[0][0], cols[0][1], False))
            if cfg["knock"]:
                ev = None if beta is None else (KNOCK_AT, beta)
                c, g = draw_places(r, b, KNOCK_T, br_places[0:2], gn, rates, keyed, event=ev)
                win2.append((KNOCK_T, c, g, True))
            hit.append((statistic(evidence(wins[bi] + win2, use)) > level).mean())
    return float(np.mean(hit))


def draw_places(rng, b, T, places, gain, rates, keyed, event=None):
    """like draw(), but each trial has its own places [P, trials]: draw at all places needed, then pick"""
    need = np.unique(places)
    c, g = draw(rng, b, T, list(need), places.shape[1], gain, rates=rates, event=event, keyed=keyed)
    idx = np.searchsorted(need, places)                                                      # [P, trials]
    return np.take_along_axis(c, idx[None, :, :], axis=1), g


def calibrate(B):
    """level at which the copy finds what the saved runs found: 88 of 324 at 32 places x 120 s"""
    plan = [(120, [i], False) for i in range(32)]
    rng = np.random.default_rng(1)
    scores, post = [], []
    for b in B:
        if b["post"] == "cat":
            continue
        win = [(T, *draw(rng, b, T, p, TRIALS, np.ones(32)), k) for T, p, k in plan]
        scores.append(statistic(evidence(win, ())))
        post.append(b["post"])
    S = np.array(scores)
    level = float(np.quantile(S, 1 - 88 / 324))
    shares_ = {p: round(float((S[np.array(post) == p] > level).mean()), 3) for p in POSTS}
    return level, shares_, plan


def main():
    t0 = time.time()
    outdir, job = sys.argv[2], sys.argv[3]
    B = bodies()
    if job == "cal":
        level, sh, plan = calibrate(B)
        print("level", round(level, 2), "found", sh, "(saved runs: standing 0.67, sitting 0.112, lying 0.028)", f"{time.time() - t0:.0f} s", flush=True)
        T, W = null_samples(plan, (), 6000)
        a, se, n = alpha_at(T, W, level)
        print("chance that noise alone passes this level at one spot: %.2e +- %.1e (%d draws above)" % (a, se, n), f"{time.time() - t0:.0f} s", flush=True)
        json.dump(dict(level=level, alpha=a, se=se, shares=sh), open(f"{outdir}/cal.json", "w"))
        return
    alpha = json.load(open(f"{outdir}/cal.json"))["alpha"]
    name, cols, movesel = sys.argv[4], [int(x) for x in sys.argv[5].split(",")], sys.argv[6].split(",")
    cfg = dict(BASE, **ROWS[name])
    res = run_row(cfg, B, alpha, {"t0": t0}, cols, movesel)
    tag = "%s_%s_%s" % (name.replace(" ", "_").replace("+", "plus"), "".join(map(str, cols)), "".join(movesel))
    json.dump(dict(row=name, **res), open(f"{outdir}/row_{tag}.json", "w"))
    print("ROW", name, res, f"{time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
