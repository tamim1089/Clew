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
"""Sionna RT 2.2.1, edge echo: which edge term gets the wall's reflection. Textbook (Luebbers 1984, metal: Kouyoumjian and Pathak 1974): the shadow terms d1, d2 stand alone, the mirror terms d3, d4 are multiplied by the reflection.
The library multiplies d1 and d4 by the reflection of the lit face, and d2 and d3 by -1 (thin sheets). With sim/edge_fix.py that is exact on metal for the field across the rim; for the field along the rim (our V antennas on upright rims) d1 and d3 have the wrong sign.
Found 2026-12-22 10:14 with sim/lab/edge_terms.py. OFF by default: EDGE_MIX=1 puts the textbook order in place, and takes the place of edge_fix.py's formula. The edge still counts as opaque: energy that passes through the sheet is not taken off d1, d2.
Import after the mitsuba variant is set."""
import inspect, os, textwrap
import sionna.rt.radio_materials.radio_material as _m
SWAP = (("d14 = d1 - d4", "d14 = d4; d12 = d1 + d2"), ("d23 = d2 - d3", "d23 = d3"), ("wide_exterior = exterior_angle > dr.pi + phi_prime", "wide_exterior = mi.Bool(False)"),
        ("real = r_0_real_d14 + r_n_real_d23", "real = r_0_real_d14 + r_n_real_d23 - mi.Matrix2f(d12.real, 0, 0, d12.real)"), ("imag = r_0_imag_d14 + r_n_imag_d23", "imag = r_0_imag_d14 + r_n_imag_d23 - mi.Matrix2f(d12.imag, 0, 0, d12.imag)"))


def switch(on):
    C = _m.RadioMaterial
    if not hasattr(C, "_before_mix"):
        t = inspect.getsource(_m).split("\n"); a = next(i for i, l in enumerate(t) if l.startswith("    def _diffraction_matrix(")); b = next(i for i in range(a + 2, len(t)) if t[i].startswith(("    def ", "    @"))); s = textwrap.dedent("\n".join(t[a:b]))
        for q, r in SWAP: assert s.count(q) == 1, "Sionna's edge formula changed: run sim/lab/edge_terms.py again"; s = s.replace(q, r)
        exec(compile(s, "edge_mix", "exec"), _m.__dict__); C._mixed = _m.__dict__.pop("_diffraction_matrix"); C._before_mix = C._diffraction_matrix
    C._diffraction_matrix = C._mixed if on else C._before_mix


if os.environ.get("EDGE_MIX") == "1": switch(True)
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
    tx = [(*p, "p") for p in A.to_house(side, [(x, -A.DIST, z) for z in (2.0, 2.3)])]; rx = [(*p, "p") for p in A.to_house(side, [(x + u, -A.DIST, z) for z in (2.0, 2.3) for u in np.linspace(-.85, .85, 18)])]; H, BY = {}, {}
    for name, D, s, mix, seed in (("8", 8, "1", 0, 42), ("8 again", 8, "1", 0, 42), ("8 seed 43", 8, "1", 0, 43), ("8 library distance", 8, "0", 0, 42), ("8 textbook terms", 8, "1", 1, 42), ("9", 9, "1", 0, 42), ("12", 12, "1", 0, 42)):
        os.environ["S_FIX"] = s; edge_mix.switch(bool(mix)); K.SEED = seed; t = time.time(); hs = []; by = collections.defaultdict(list)
        for q in tx:
            h, n = K.run_window(xml, objs, [q], rx, D, rays); hs.append(h[:, 0]); lay = lambda z: np.array([z[list(P["u"]).index(i), 0] if i in P["u"] else np.zeros(len(F)) for i in range(len(rx))])
            for c in range(1, 13): by[c].append(lay(P["by"][c]) if c in P["by"] else np.zeros((len(rx), len(F))))
        H[name] = np.concatenate(hs); BY[name] = {c: np.concatenate(v) for c, v in by.items()}; print(f"x {x} {name}: {time.time() - t:.0f} s, paths by touches {P['count'].tolist()}, most wanted {max(p[0] for p in K.PATH_COUNT):,}", flush=True); K.PATH_COUNT.clear()
    f = lambda h: np.abs((h * w) @ X.T); top = f(H["8"])[:, np.abs(d) < .3].max(); L = lambda h: "".join(f"{20 * np.log10(np.sqrt((f(h)[:, (d >= a) & (d < b)] ** 2).mean()) / top + 1e-15):7.1f}" for a, b in B)
    H["9 cut"] = H["9"] - BY["9"][9]; print(f"x {x} m, dB under the outer wall echo, parts 0.5-2, 2-4, 4-7, 7-10 m deep\n  echo, depth 8              {L(H['8'])}\n  echo, depth 12             {L(H['12'])}")
    for a in ("8 again", "8 seed 43", "9 cut", "9", "12", "8 library distance", "8 textbook terms"): print(f"  8 minus {a:19s}{L(H['8'] - H[a])}")
    for c in range(1, 13): print(f"  only {c:2d} touches (depth 12) {L(BY['12'][c])}")
    sys.stdout.flush()
EOF_RD
cd /content/clew; export VILLA=G501 HARD=1 SIDE=back FB_DB=20 ELEMENT=tr38901 DIFFRACTION=1 FAST=1 OMP_NUM_THREADS=2 RAY_PASS=$(cat /content/ray_pass 2>/dev/null || echo 0.8) RAYS=4000000 SPEC_TABLE=134217728 HOLLOW=0 PYTHONPATH=/content/rd:/content/clew/sim:/content/clew/sim/lab
O=/content/out/results/oneside/around/profile; mkdir -p $O; nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader
python3 -W ignore /content/rd/depth_need.py 2>&1 | tee $O/depth_need.txt & P=$!
while kill -0 $P 2>/dev/null; do nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader | tr '\n' ';'; echo; sleep 20; done; rm -rf data/oneside/scene_A_bnd_vG501_dn*; echo END
