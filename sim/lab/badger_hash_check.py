"""The tracer's duplicate table, redone in numpy (no card, no tracing): how many real paths does it throw away, and what gets them back?
Library code redone: sb_candidate_generator.py. A chain's hash is FNV-1a over its surfaces; per receiver t it is hashed once more with t and
the low 27 bits pick a slot in each of two tables. A taken slot means "seen before" and the path is dropped. Counted here: chains x receivers
as in the G502 pole window (36 receivers, about 66,000 chains a sender = 2.4 million entries). Calculated, not traced: chains are random
sequences of 300 surfaces and every chain is taken as found by the rays, in random order. Ray luck is not in here.
"""
import numpy as np

P, OFFSET = np.uint64(1099511628211), np.uint64(14695981039346656037)
BITS, T, C = 27, 36, 66_000


def fnv(x, h, nbytes):
    for _ in range(nbytes):
        h = (h ^ (x & np.uint64(255))) * P; x = x >> np.uint64(8)
    return h


def mix(h):                                                     # the proposed line: the low bits then depend on all 64 bits
    h = h ^ (h >> np.uint64(32)); h = h * np.uint64(0xD6E8FEB86659FD93); return h ^ (h >> np.uint64(32))


rng = np.random.default_rng(1)
planes = rng.integers(0, 2**63, (2, 300), dtype=np.uint64) * np.uint64(2)          # two quantisations, "round" and "floor"
raw = rng.integers(0, 300, (6, 3 * C)); raw[np.arange(6)[:, None] >= rng.choice(6, 3 * C, p=[.004, .046, .2, .25, .25, .25]) + 1] = -1
raw = np.unique(raw, axis=1); raw = raw[:, rng.permutation(raw.shape[1])[:C]]                    # distinct chains of 1 to 6 surfaces
length = (raw >= 0).sum(0); steps = np.maximum(raw, 0)
assert raw.shape[1] == C
entry_chain = np.repeat(np.arange(C), T); entry_t = np.tile(np.arange(T, dtype=np.uint64), C)


def stored(order_seed, key, mixed):
    """which (chain, receiver) entries the two tables let through, for one trace"""
    slot = []
    for table in range(2):
        h = np.full(C, OFFSET)
        for d in range(6):
            x = planes[table][steps[d]] ^ key
            h = np.where(d < length, fnv(x, h, 8), h)
        ht = fnv(entry_t, h[entry_chain], 4)
        slot.append((mix(ht) if mixed else ht) & np.uint64(2**BITS - 1))
    order = np.random.default_rng(order_seed).permutation(len(entry_t))
    ok = np.zeros(len(order), bool); _, first = np.unique(slot[0][order], return_index=True); first = np.sort(first)
    _, second = np.unique(slot[1][order][first], return_index=True)
    ok[order[first[second]]] = True
    return ok


def trace(seed, turns, mixed):
    """union of the turns of one trace; turn 0 has no key, as in sim/aim_rays.py"""
    r = np.random.default_rng([seed, 7]); got = np.zeros(C * T, bool)
    for k in range(turns):
        key = np.uint64(0) if k == 0 else np.uint64(r.integers(1, 2**63))
        got |= stored([seed, k], key, mixed)
    return got


db = lambda x: 10 * np.log10(max(x, 1e-9))
print(f"{C:,} chains x {T} receivers = {C * T:,} entries in 2^{BITS} slots ({C * T / 2**BITS:.1%} full)")
print("what            turns   entries lost   chains lost for over half the receivers   two traces differ in")
for label, mixed in (("as it is", False), ("with the mix", True)):
    for turns in (1, 2, 4):
        a, b = trace(42, turns, mixed), trace(43, turns, mixed)
        per = (~a).reshape(C, T).sum(1)
        print(f"{label:14s} {turns:5d} {np.mean(~a):14.3%} {np.mean(per > T // 2):20.3%} {'':20s} {np.mean(a != b):9.3%} = {db(np.mean(a != b)):4.0f} dB")
