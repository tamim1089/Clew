for p in $(pgrep -f '/content/rd/depth_need.py') $(pgrep -f 'cpu_jobs/reality_depth3.sh'); do echo "stop $p: $(tr '\0' ' ' < /proc/$p/cmdline | cut -c1-90)"; kill $p; done; sleep 2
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
cat > depth_need.py <<'EOF_RD'
"""Wall echoes by depth, dB under the outer wall echo: largest touch number 8, 9 (9-touch paths dropped), 12, second seed, edge distance as in the library (S_FIX=0), textbook edge terms (EDGE_MIX=1). Also the strength by number of touches at depth 12. Simulated.
Usage: VILLA=G501 SIDE=back HARD=1 RAYS=4000000 python sim/lab/depth_need.py"""
import os, sys, time; sys.path[:0] = ["sim", "sim/lab"]; os.environ["HARD"] = "1"; import numpy as np, walk as K, around as A, fast_sum, s_fix, edge_mix, collections
side = os.environ["SIDE"]; os.environ["VILLA"] += f"_dn{os.getpid()}"; K.YAW_DEG = A.YAW[side]; xml, objs = K.build("A_bnd"); rays = int(os.environ["RAYS"]); K.PANEL_W = 99; P = {}
keep0, sum0 = fast_sum.keep_first, fast_sum.tone_sums
def keep(pair, tau, inter, *r): k = keep0(pair, tau, inter, *r); P["n"] = (inter[:, k] != 0).sum(0); P["edge"] = (inter[:, k] == 8).any(0); return k
def sums(pair, a, t, freqs, fc, **o):
    u, h = sum0(pair, a, t, freqs, fc, **o); P["u"] = u; P["by"] = {}
    for q in range(1, 13):
        m = P["n"] == q
        if m.any(): b = a.copy(); b[~m] = 0; P["by"][q] = sum0(pair, b, t, freqs, fc, **o)[1]
    P["count"] = np.bincount(P["n"], minlength=13); return u, h
fast_sum.keep_first, fast_sum.tone_sums = keep, sums
F = K.FREQS; w = np.hanning(len(F)); G = np.arange(0, 14, .02); X = np.exp(2j * np.pi * np.outer(G, F) * 2 / 299792458.) / len(F); d = G - A.DIST; B = ((.5, 2), (2, 4), (4, 7), (7, 10))
for x in (6.1, 9.1):
    tx = [(*p, "p") for p in A.to_house(side, [(x, -A.DIST, z) for z in (2.0, 2.3)])]; rx = [(*p, "p") for p in A.to_house(side, [(x + .025 + u, -A.DIST, z) for z in (2.0, 2.3) for u in np.linspace(-.85, .85, 9)])]; H, BY = {}, {}
    for name, D, s, mix, seed in (("8", 8, "1", 0, 42), ("8 again", 8, "1", 0, 42), ("8 seed 43", 8, "1", 0, 43), ("8 library distance", 8, "0", 0, 42), ("8 metal form", 8, "1", 1, 42), ("8 thin slab", 8, "1", 2, 42), ("9", 9, "1", 0, 42), ("12", 12, "1", 0, 42)):
        os.environ["S_FIX"] = s; edge_mix.switch(mix); K.SEED = seed; t = time.time(); hs = []; by = collections.defaultdict(list)
        for q in tx:
            import gc, drjit as dr; gc.collect(); dr.flush_malloc_cache(); h, n = K.run_window(xml, objs, [q], rx, D, rays); hs.append(h[:, 0]); lay = lambda z: np.array([z[list(P["u"]).index(i), 0] if i in P["u"] else np.zeros(len(F)) for i in range(len(rx))])
            for c in range(1, 13): by[c].append(lay(P["by"][c]) if c in P["by"] else np.zeros((len(rx), len(F))))
        H[name] = np.concatenate(hs); BY[name] = {c: np.concatenate(v) for c, v in by.items()}; print(f"x {x} {name}: {time.time() - t:.0f} s, paths by touches {P['count'].tolist()}, most wanted {max(p[0] for p in K.PATH_COUNT):,}", flush=True); K.PATH_COUNT.clear()
    f = lambda h: np.abs((h * w) @ X.T); top = f(H["8"])[:, np.abs(d) < .3].max(); L = lambda h: "".join(f"{20 * np.log10(np.sqrt((f(h)[:, (d >= a) & (d < b)] ** 2).mean()) / top + 1e-15):7.1f}" for a, b in B)
    q_ = np.abs(H['8 again'] - H['8']).max() / np.abs(H['8']).max(); print(f'same setting twice, largest difference {q_:.1e}'); assert q_ < .01, 'the same setting twice does not agree'
    np.savez(os.environ.get('OUT_NPZ', '/tmp/dn') + f'_{x}.npz', by12=np.array([BY['12'][c] for c in range(1, 13)]).astype(np.complex64), **{'h_' + k.replace(' ', '_'): v for k, v in H.items()}); assert all(np.isfinite(v).all() for v in H.values())
    H["9 cut"] = H["9"] - BY["9"][9]; print(f"x {x} m, dB under the outer wall echo, parts 0.5-2, 2-4, 4-7, 7-10 m deep\n  echo, depth 8              {L(H['8'])}\n  echo, depth 12             {L(H['12'])}")
    for a in ("8 again", "8 seed 43", "9 cut", "9", "12", "8 library distance", "8 metal form", "8 thin slab"): print(f"  8 minus {a:19s}{L(H['8'] - H[a])}")
    for c in range(1, 13): print(f"  only {c:2d} touches (depth 12) {L(BY['12'][c])}")
    sys.stdout.flush()
EOF_RD
cd /content/clew; export OUT_NPZ=/content/out/results/oneside/around/profile/depth_need VILLA=G501 HARD=1 SIDE=back FB_DB=20 ELEMENT=tr38901 DIFFRACTION=1 FAST=1 OMP_NUM_THREADS=2 RAY_PASS=$(cat /content/ray_pass 2>/dev/null || echo 0.8) RAYS=4000000 SPEC_TABLE=67108864 HOLLOW=0 PYTHONPATH=/content/rd:/content/clew/sim:/content/clew/sim/lab
O=/content/out/results/oneside/around/profile; mkdir -p $O; nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader
flock /content/gpu_test.lock python3 -W ignore /content/rd/depth_need.py 2>&1 | tee $O/depth_need.txt & P=$!
M=0; while kill -0 $P 2>/dev/null; do u=$(nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader,nounits | awk -F', ' -v p="$(pgrep -f '/content/rd/depth_need.py' | tr '\n' ' ')" 'BEGIN{n=split(p,q," "); for(i in q) k[q[i]]=1} k[$1]{print $2}' | sort -n | tail -1); [ "${u:-0}" -gt $M ] && M=$u && echo "my card memory $M MiB"; [ "${u:-0}" -gt 5000 ] && { echo 'over 5000 MiB, I stop myself'; kill $(pgrep -f '/content/rd/depth_need.py'); }; sleep 1; done; rm -rf data/oneside/scene_A_bnd_vG501_dn*; echo END
