"""No edge echo from places that are not edges. Our walls are many flat pieces with their own corner points, and Sionna RT takes every rim of a piece for a free edge.
G501, 2026-12-22, simulated: 10,338 of 14,597 paths at the back were such edges (own count; fault found with sim/lab/edge_seam.py).
Here an edge is refused in the ray generator when
 1. the plane goes on 1 cm behind the edge with the same material (a seam inside one wall), or
 2. the edge touches another surface within 1 cm (wall end at a wall, wall top at a slab, cupboard foot on the floor).
Rims, box corners, door and window openings stay. Seams between two materials stay too; sim/seams.py scales them.
Import after the mitsuba variant is set. SEAM_RAYS=0 = the library's way."""
import os
import drjit as dr, mitsuba as mi
import sionna.rt.path_solvers.sb_candidate_generator as _g
E, H = 0.01, 0.0015                                           # metres past the edge, metres off the surface
_C = _g.SBCandidateGenerator
if os.environ.get("SEAM_RAYS", "1") != "0" and not hasattr(_C, "_seam_done"):
    _loop, _f, _S = _C._shoot_and_bounce, _g.sample_wedge_diffraction_point, {}

    def _shoot_and_bounce(self, mi_scene, *a, **k):
        _S["s"] = mi_scene; return _loop(self, mi_scene, *a, **k)

    def _point(si, ray_origin, ki_world, sample1, edge_diffraction, active=True):
        ok, w, p = _f(si, ray_origin, ki_world, sample1, edge_diffraction, active)
        m = mi.MeshPtr(si.shape); i = m.face_indices(w.prim0, ok); c = (m.vertex_position(i.x, ok) + m.vertex_position(i.y, ok) + m.vertex_position(i.z, ok)) / 3
        n = mi.Vector3f(w.n0); u = dr.cross(w.e_hat, n); u = dr.normalize(u) * dr.sign(dr.dot(u, p - c)); s = _S["s"]; free = ok & (w.primn == w.prim0)
        h = s.ray_intersect_preliminary(mi.Ray3f(p + E * u + H * n, -n, 2 * H, 0., mi.Color0f()), coherent=False, active=free)
        same = h.is_valid() & (h.shape.bsdf() == si.shape.bsdf())
        touch = s.ray_test(mi.Ray3f(p - E * u + H * n, u, 2 * E, 0., mi.Color0f()), coherent=False, active=free & ~same)
        return ok & ~same & ~touch, w, p
    _C._shoot_and_bounce = _shoot_and_bounce; _g.sample_wedge_diffraction_point = _point; _C._seam_done = True
