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
