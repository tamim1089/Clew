mkdir -p /content/rd; cd /content/rd
cat > s_fix.py <<'EOF_RD'
"""Repair for sionna.rt 2.2.1, FieldCalculator._diffraction_compute_s_s_prime. For a path with fewer touches than the largest depth the library
walks one step too far, to the first empty touch slot, where image_method.py has left the edge point: the distance becomes edge, last touch, back to the
edge, target. Edge echoes that touch something after the edge come out about 6 dB too weak. Here the walk stops at the last real touch. S_FIX=0 = the library's own way. Simulated scans before 2026-12-22 10:12 have edge echoes of wrong strength.
Test: sim/lab/s_check.py. Import after the mitsuba variant is set."""
import os
import drjit as dr, mitsuba as mi
from sionna.rt.constants import InteractionType
from sionna.rt.path_solvers.field_calculator import FieldCalculator as C

CHECK = []                                                     # S_CHECK=1: library's s and s', repaired s and s', touches, has an edge


@dr.syntax
def right(self, paths, src, tgt):
    n = paths.buffer_size; s = dr.zeros(mi.Float, n); sp = dr.zeros(mi.Float, n)
    active = dr.full(mi.Bool, True, n); after = dr.full(mi.Bool, False, n); prev = dr.copy(src); depth = dr.full(mi.UInt, 1, n); last = paths.max_depth
    while dr.hint(active, mode=self.loop_mode):
        kind = paths.get_interaction_type(depth, active)
        active &= kind != InteractionType.NONE                 # missing in the library: an empty slot is not a touch
        v = paths.get_vertex(depth, active); step = dr.norm(v - prev)
        s[after & active] += step
        sp[~after & active] += step
        after |= active & (kind == InteractionType.DIFFRACTION)
        prev = dr.select(active, v, prev)
        depth += 1
        active &= depth <= last
    end = dr.norm(tgt - prev)
    s[after] += end
    sp[~after] += end
    return s, sp


def pick(self, paths, src, tgt):
    if os.environ.get("S_CHECK") == "1":
        import numpy as np
        k = np.array(paths._interaction_types).reshape(paths.buffer_size, -1); CHECK.append([np.array(q) for q in (*C._s_library(self, paths, src, tgt), *right(self, paths, src, tgt))] + [(k != 0).sum(1), (k == 8).any(1)])
    return (right if os.environ.get("S_FIX", "1") == "1" else C._s_library)(self, paths, src, tgt)


if not hasattr(C, "_s_library"): C._s_library = C._diffraction_compute_s_s_prime; C._diffraction_compute_s_s_prime = pick
EOF_RD
cat > edge_mix.py <<'EOF_RD'
"""Sionna RT 2.2.1, edge echo of a free rim of a thin sheet: which edge term gets the sheet's reflection R and passage T.
The library multiplies d1 and d4 by R of the lit face and d2 and d3 by -1. Right at both light edges for an opaque sheet, wrong between them for the field along the rim, and the jump at the shadow edge is 1 instead of 1 - T.
EDGE_MIX=1: metal textbook, d1 + d2 + R (d3 + d4), opaque sheet. EDGE_MIX=2: thin slab, (1 - T)(d1 + d2) + R (d3 + d4), T and R from the library's own slab formula, both polarisations.
Only free rims (both faces belong to one flat sheet) change; box corners keep the formula of edge_fix.py. OFF by default. Found 2026-12-22 10:14 (sim/lab/edge_terms.py), checked with sim/lab/edge_smooth.py. Import after the mitsuba variant is set."""
import inspect, os, textwrap
import sionna.rt.radio_materials.radio_material as _m
import edge_fix                                                # first, so that form 0 is the library with the right mirror sign
SWAP = (("d14 = d1 - d4", "d14 = dr.select(rim, d4, d1 + d4); d12 = dr.select(rim, d1 + d2, mi.Complex2f(0.))"), ("d23 = d2 - d3", "d23 = dr.select(rim, d3, d2 + d3)"),
        ("wide_exterior = exterior_angle > dr.pi + phi_prime", "rim = dr.dot(n0_local, nn_local) < -0.999; wide_exterior = (exterior_angle > dr.pi + phi_prime) & ~rim\n    t_te_0, t_tm_0 = itu_coefficients_single_layer_slab(dr.abs(dr.dot(ki_local, n0_local)), eta, self._d, wavelength)[2:]\n    back_ = jones_matrix_rotator(ki_local, e_i_s_0_hat, phi_hat_prime); one_ = PASS\n    s_real = back_ @ mi.Matrix2f(1. - one_ * t_te_0.real, 0, 0, 1. - one_ * t_tm_0.real) @ w_0_in; s_imag = back_ @ mi.Matrix2f(-one_ * t_te_0.imag, 0, 0, -one_ * t_tm_0.imag) @ w_0_in"),
        ("real = r_0_real_d14 + r_n_real_d23", "real = r_0_real_d14 + r_n_real_d23 - (s_real * d12.real - s_imag * d12.imag)"), ("imag = r_0_imag_d14 + r_n_imag_d23", "imag = r_0_imag_d14 + r_n_imag_d23 - (s_imag * d12.real + s_real * d12.imag)"))


def switch(mode):
    C = _m.RadioMaterial; mode = int(mode)
    if not hasattr(C, "_mixed"):
        t = inspect.getsource(_m).split("\n"); a = next(i for i, l in enumerate(t) if l.startswith("    def _diffraction_matrix(")); b = next(i for i in range(a + 2, len(t)) if t[i].startswith(("    def ", "    @"))); s = textwrap.dedent("\n".join(t[a:b]))
        for q, r in SWAP: assert s.count(q) == 1, "Sionna's edge formula changed: run sim/lab/edge_terms.py again"; s = s.replace(q, r)
        C._mixed = {0: C._diffraction_matrix}
        for k in (1, 2): exec(compile(s.replace("PASS", f"{k - 1}."), "edge_mix", "exec"), _m.__dict__); C._mixed[k] = _m.__dict__.pop("_diffraction_matrix")
    C._diffraction_matrix = C._mixed[mode]


if os.environ.get("EDGE_MIX", "0") != "0": switch(os.environ["EDGE_MIX"])
EOF_RD
cat > edge_rule.py <<'EOF_RD'
"""Does the thin slab edge form (EDGE_MIX=2) change what the radar receives by more than another seed does? Received echo: all paths of a pair with their phases, 401 tones. Simulated. One side per call.
Walls: places in front of windows and of plain wall, difference per depth, dB under that place's outer wall echo. Doors: strength in the depth window of the leaf (straight on) and of the rim (1.2 m to the side, so that the flat wall is not at the same range), shut and open apart.
Usage: VILLA=G501 SIDE=back HARD=1 RAYS=4000000 python edge_rule.py walls|doors <out.json>"""
import os, sys, time, json, gc; sys.path[:0] = ["sim", "sim/lab"]; os.environ["HARD"] = "1"; import numpy as np, walk as K, around as A, s_fix, edge_mix, villa as V
side = os.environ["SIDE"]; what, out = sys.argv[1:3]; os.environ["VILLA"] += f"_er{os.getpid()}"; K.YAW_DEG = A.YAW[side]; xml, objs = K.build("A_bnd"); K.PANEL_W = 99; rays = int(os.environ["RAYS"]); W, D = 15.0, V.OUT["depth"]
F = K.FREQS; w = np.hanning(len(F)); G = np.arange(0, 16, .02); X = np.exp(2j * np.pi * np.outer(G, F) * 2 / 299792458.) / len(F); prof = lambda h: (h * w) @ X.T
FORMS = (("lib", 0, 42), ("lib again", 0, 42), ("seed", 0, 43), ("slab", 2, 42), ("slab seed", 2, 43)); FORMS = [q for q in FORMS if q[0] in os.environ.get("ONLY", "lib,seed,slab").split(",")]
def runs(t, r):
    import drjit as dr
    tx = [(*p, "p") for p in A.to_house(side, t)]; rx = [(*p, "p") for p in A.to_house(side, r)]; H = {}
    for n, m, s in FORMS: edge_mix.switch(m); K.SEED = s; gc.collect(); dr.flush_malloc_cache(); H[n] = prof(np.concatenate([K.run_window(xml, objs, [q], rx, 8, rays)[0][:, 0] for q in tx]))
    assert all(np.isfinite(v).all() for v in H.values()); return H
res = []; DIST = A.DIST; L = lambda x: float(20 * np.log10(x + 1e-15)); rms = lambda x: np.sqrt((np.abs(x) ** 2).mean())
face = next(q for q in V.WALLS if q["name"] == {"front": "facade"}.get(side, side)); flip = (lambda u: u)
if what == "walls":
    win = [(a, b) for a, b, z0, z1, *_ in face["windows"] if z0 < 2.0 < z1]; dr_ = [(a, b) for a, b in face["doors"]]; P = [("window", round((a + b) / 2, 2)) for a, b in win]; free = [x for x in np.arange(1.5, face["b"] - 1.4, .5) if all(x < a - .8 or x > b + .8 for a, b in win + dr_)]; n = min(3, len(free)); P += [("plain wall", round(float(free[i]), 2)) for i in np.linspace(0, len(free) - 1, n).round().astype(int)]
    for g, x in P:
        t0 = time.time(); H = runs([(x, -DIST, 2.0)], [(x + .025 + u, -DIST, z) for z in (2.0, 2.3) for u in np.linspace(-.85, .85, 9)]); d = G - DIST; top = max(np.abs(H["lib"][:, np.abs(d) < .3]).max(), 1e-15); row = dict(side=side, group=g, x=x)
        for n, h in (("echo", H["lib"]), ("seed", H["seed"] - H["lib"]), ("slab", H["slab"] - H["lib"])): row[n] = [round(L(rms(h[:, (d >= a) & (d < b)]) / top), 1) for a, b in ((.5, 2), (2, 4), (4, 7), (7, 10))]
        row["wall"] = round(L(top), 1); res.append(row); print(f"{side} {g:10s} x {x:5.2f} | echo {row['echo']} | seed {row['seed']} | slab {row['slab']} | {time.time() - t0:.0f} s", flush=True)
else:
    inv = {"back": lambda x, y: (x, D - y), "front": lambda x, y: (x, y), "west": lambda x, y: (y, x), "east": lambda x, y: (y, W - x)}[side]; along = "x" if side in ("front", "back") else "y"
    for q in V.WALLS:
        if q["axis"] != along or not q["doors"]: continue
        for i, (a, b) in enumerate(q["doors"]):
            z = 2.0 if q["z"][0] == 0 or q["name"] == "facade" else 4.2; m = (a + b) / 2; n, deep = inv(*((m, q["at"]) if along == "x" else (q["at"], m)))
            if deep < .3 or deep > 9: continue
            shut = f"furn_door_{q['name']}_{i}" in objs; s0 = n + (1.2 if n < face["b"] / 2 else -1.2) + ((b - a) / 2) * (1 if n < face["b"] / 2 else -1); t0 = time.time(); off = (.025, .125, .225, -.075, -.175)
            j = n + ((b - a) / 2) * (1 if s0 > n else -1); walls = sum(1 for k in V.WALLS if k["axis"] == along and k["z"][0] <= z < k["z"][1] and 0 < inv(*((m, k["at"]) if along == "x" else (k["at"], m)))[1] < deep - .1 and k["a"] <= m <= k["b"]); add = .17 + .087 * walls
            H1, H2 = runs([(n, -DIST, z)], [(n + o, -DIST, z) for o in off]), runs([(s0, -DIST, z)], [(s0 + o, -DIST, z) for o in off]); R1, R2 = deep + DIST + add, np.hypot(deep + DIST, s0 - j) + add; f = lambda H, R: {k: round(L(rms(h[:, (G > R - .2) & (G < R + .2)])), 1) for k, h in H.items()}
            r = dict(side=side, door=f"{q['name']}_{i}", shut=shut, deep=round(float(deep), 2), walls=walls, face=f(H1, R1), rim=f(H2, R2)); res.append(r); print(f"{side} {r['door']:14s} {'shut' if shut else 'open'} {deep:4.1f} m deep, {walls} inner walls before it | straight on {r['face']} | rim {r['rim']} | {time.time() - t0:.0f} s", flush=True)
json.dump(res, open(out, "w"))
EOF_RD
cat > edge_rule_sum.py <<'EOF_RD'
"""Table and verdict from edge_rule.py files. Usage: python edge_rule_sum.py <folder>"""
import sys, glob, json, numpy as np
W = [q for f in sorted(glob.glob(sys.argv[1] + "/rule_walls_*.json")) for q in json.load(open(f))]; D = [q for f in sorted(glob.glob(sys.argv[1] + "/rule_doors_*.json")) for q in json.load(open(f))]
m = lambda v: 10 * np.log10(np.mean(10 ** (np.array(v) / 10), 0)); s = lambda v: "".join(f"{x:7.1f}" for x in v)
for g in ("window", "plain wall"):
    r = [q for q in W if q["group"] == g]
    if r:
        e, a, b = (m([q[k] for q in r]) for k in ("echo", "seed", "slab")); A, B = (np.array([q[k] for q in r]) for k in ("seed", "slab")); print(f"{g}, {len(r)} places, dB under the outer wall echo, 0.5-2, 2-4, 4-7, 7-10 m (power mean)\n  echo {s(e)}\n  seed {s(a)}\n  slab {s(b)}\n  slab minus seed, middle over places {s(np.median(B - A, 0))} | places where slab > seed {(B > A).sum(0).tolist()}\n  -> {'PASSES the rule for a restart' if (b > a)[:3].any() else 'below the seed difference at every depth to 7 m'}")
for name, k, c in (("leaf, straight on", "face", True), ("rim of shut door (leaf and jamb)", "rim", True), ("jamb of open door", "rim", False)):
    r = [q for q in D if q["shut"] == c]
    if r:
        x = np.array([[abs(q[k]["slab"] - q[k]["lib"]), abs(q[k]["seed"] - q[k]["lib"])] for q in r]); print(f"{name}: {len(r)} places, absolute change: slab middle {np.median(x[:, 0]):.1f} dB, over 3 dB in {(x[:, 0] > 3).sum()} | seed middle {np.median(x[:, 1]):.1f} dB, over 3 dB in {(x[:, 1] > 3).sum()}  -> {'PASSES' if np.median(x[:, 0]) > 2 or np.mean(x[:, 0] > 3) > .25 else 'below the rule'}")
EOF_RD
cd /content/clew; export VILLA=G501 HARD=1 FB_DB=20 ELEMENT=tr38901 DIFFRACTION=1 FAST=1 OMP_NUM_THREADS=2 RAY_PASS=$(cat /content/ray_pass 2>/dev/null || echo 0.8) RAYS=4000000 SPEC_TABLE=134217728 HOLLOW=0 PYTHONPATH=/content/rd:/content/clew/sim:/content/clew/sim/lab
O=/content/out/results/oneside/around/profile/edge_rule; mkdir -p $O; rm -f $O/*.json
for w in walls doors; do for s in back front west east; do SIDE=$s flock /content/gpu_test.lock python3 -W ignore /content/rd/edge_rule.py $w $O/rule_${w}_$s.json & P=$!
while kill -0 $P 2>/dev/null; do u=$(nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader,nounits | awk -F', ' -v p="$(pgrep -f '/content/rd/edge_rule.py' | tr '\n' ' ')" 'BEGIN{n=split(p,q," "); for(i in q) k[q[i]]=1} k[$1]{print $2}' | sort -n | tail -1); [ "${u:-0}" -gt 5000 ] && { echo "over 5000 MiB, I stop myself"; kill $(pgrep -f '/content/rd/edge_rule.py'); }; sleep 1; done; done; python3 /content/rd/edge_rule_sum.py $O; done | tee $O/table.txt
rm -rf data/oneside/scene_A_bnd_vG501_er*; echo END
