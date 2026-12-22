"""From 20 m only 1.6 % of evenly spread rays hit the house, and two traces with different random numbers disagreed by 5 to 6 dB under the loudest inner echo at 8 to 10 m depth (sim/lab/badger_far_check.py, 2026-12-22 23:20).
Here the share AIM of each sender's rays goes evenly over the window of directions that holds the house (and its mirror image in the ground), the rest evenly over the whole sphere.
A ray only finds a path. The strength is computed afterwards from the found path, so it does not depend on where the rays go. That holds without rough-surface scattering (diffuse_reflection=False in walk_hollow.py).
AIM = share, for example 0.9. Not set = the library's way. AIM_M = metres added round the house, default 1. Import after the mitsuba variant is set.
turn(k, seed): other random numbers for turn k of UNION (walk_hollow.py). The lattice of directions is shifted, and the duplicate table gets another key. The library stores each chain in a table by
the low bits of a hash; with 2.4 million chains of one sender in 2^27 slots about 2 in 100 are thrown away as false repeats, and always the same ones, for all receivers of that sender. With another key
other ones are lost, so the union of the turns has them all but 1 in some thousands."""
import os
import drjit as dr, mitsuba as mi
import sionna.rt.path_solvers.sb_candidate_generator as _g
import villa as V
import ray_share                                              # first: whoever patches last decides, and share_check (2026-12-23 00:01) loaded them the wrong way round
S, M = float(os.environ.get("AIM", "0")), float(os.environ.get("AIM_M", "1"))
TOP = 7.5                                                     # metres, above the roof edge
if S > 0 and not hasattr(_g, "_aim_done"):
    _old = _g.spawn_ray_from_sources; _told = []; _shift = [0., 0.]; _key = [None]; _fnv = _g.hash_fnv1a

    def window(p):
        """per sender: middle direction, smallest and largest angle from it, smallest and largest sine of the height angle"""
        x0, x1, y0, y1 = -M, 15. + M, -M, float(V.OUT["depth"]) + M
        cx, cy = (x0 + x1) / 2 - p.x, (y0 + y1) / 2 - p.y; mid = dr.atan2(cy, cx); lo, hi = dr.zeros(mi.Float, dr.width(p.x)) + 9., dr.zeros(mi.Float, dr.width(p.x)) - 9.
        for x in (x0, x1):
            for y in (y0, y1):
                a = dr.atan2(cx * (y - p.y) - cy * (x - p.x), cx * (x - p.x) + cy * (y - p.y)); lo, hi = dr.minimum(lo, a), dr.maximum(hi, a)
        dx, dy = dr.maximum(dr.maximum(x0 - p.x, p.x - x1), 0.), dr.maximum(dr.maximum(y0 - p.y, p.y - y1), 0.); near = dr.maximum(dr.sqrt(dx * dx + dy * dy), .05)
        s = lambda z: (z - p.z) / dr.sqrt((z - p.z) ** 2 + near ** 2)
        return mid, lo, hi, s(-TOP), s(TOP)

    def spawn_ray_from_sources(lattice, samples_per_src, src_positions):
        n = int(samples_per_src); k = int(S * n); m = dr.width(src_positions.x)
        a = lattice(k); a = mi.Point2f(a.x + _shift[0], a.y + _shift[1]); a = a - dr.floor(a); e = lattice(n - k); e = mi.Point2f(e.x + _shift[0], e.y + _shift[1]); b = mi.warp.square_to_uniform_sphere(e - dr.floor(e)); mid, lo, hi, s0, s1 = window(src_positions); R = lambda v: dr.repeat(v, k)
        az = R(mid) + R(lo) + dr.tile(a.x, m) * R(hi - lo); sn = R(s0) + dr.tile(a.y, m) * R(s1 - s0); c = dr.safe_sqrt(1. - sn * sn)
        if not _told: _told.append(1); print(f"aimed rays: share {S}, window {float(dr.mean(hi - lo)[0]) * 57.3:.0f} degrees wide, rays on the house {S / (float(dr.mean((hi - lo) * (s1 - s0))[0]) / 12.566) + 1 - S:.0f} times denser", flush=True)
        # samples-first order: all rays of sender 0, then of sender 1; first k aimed, then n-k even
        i = dr.arange(mi.UInt, n * m); q = i // n; r = i % n; aim = r < k; ia, ib = q * k + dr.minimum(r, k - 1), dr.select(aim, 0, r - k)
        d = mi.Vector3f(dr.gather(mi.Float, c * dr.cos(az), ia), dr.gather(mi.Float, c * dr.sin(az), ia), dr.gather(mi.Float, sn, ia)); e = dr.gather(mi.Vector3f, b, ib)
        ray = mi.Ray3f(o=dr.repeat(src_positions, n), d=dr.normalize(dr.select(aim, d, e))); ray.time = dr.zeros(mi.Float, n * m); return ray
    def salted(x, **k):
        return _fnv(x ^ _key[0] if _key[0] is not None and isinstance(x, mi.UInt64) else x, **k)

    def turn(k, seed=42):
        r = __import__("numpy").random.default_rng([k, seed]); _shift[:] = [dr.opaque(mi.Float, float(v)) for v in r.random(2)] if k else [0., 0.]
        _key[0] = dr.opaque(mi.UInt64, int(r.integers(1, 2**63))) if k else None
        _set(k)
    _g.hash_fnv1a = salted; _g.spawn_ray_from_sources = spawn_ray_from_sources; _g._aim_done = True

# Which way a searching ray goes at a surface. sim/ray_share.py already replaced the library's strength-weighted toss by a fixed share (RAY_PASS, 0.8 of the rays go through in the villa scans).
# EVEN = shares per turn of UNION, for example "0.8,0.5": odd turns favour deep walls (many passes), even turns favour corners (many bounces). EVEN=1 means 0.5 in every turn. Not set = ray_share decides.
# The strength of a found path is computed afterwards and does not depend on this (Badger, docs/debate/agents/proof/union_and_hardware.md, 2026-12-22 23:55).
SHARES = [float(q) for q in {"1": "0.5"}.get(os.environ.get("EVEN", ""), os.environ.get("EVEN", "")).split(",") if q and q != "0"]; _pass = [None]
def shares(new): SHARES[:] = new; _pass[0] = None
def _set(k): _pass[0] = dr.opaque(mi.Float, SHARES[k % len(SHARES)]) if SHARES else None
from sionna.rt import RadioMaterial as _R
if not hasattr(_R, "_even_done"):
    _prob = _R._event_probabilities
    def _even(self, *k, **q):
        r, d, t, none = _prob(self, *k, **q)
        if not SHARES: return r, d, t, none
        if _pass[0] is None: _set(0)
        both = (r > 1e-4) & (t > 1e-4) & (d <= 0.); tot = r + t; return dr.select(both, (1. - _pass[0]) * tot, r), d, dr.select(both, _pass[0] * tot, t), none
    _R._event_probabilities = _even; _R._even_done = True
