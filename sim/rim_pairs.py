"""Box corners: where two faces of a box meet, two rims lie on one line. Sionna RT 2.2.1 knows an edge in its duplicate table by its two end points only, so the second rim is dropped as a copy; fast_sum.keep_first would drop it too (same object, point and delay).
Found 2026-12-22 10:36 (sim/lab/corner_rims.py). Here 1. the direction of the face goes into the key, 2. the strengths of the rims of different faces at one point are added into one path before copies are taken out.
What stays wrong: the sum of two free rims stands in for a true corner (sim/lab/corner_check.py gives the size). OFF by default: RIM_PAIRS=1 switches it on. One import in run_window after seam_rays, edge_mix is enough."""
import os, numpy as np
import drjit as dr, mitsuba as mi, seams
import sionna.rt.path_solvers.sb_candidate_generator as _g, sionna.rt.path_solvers.path_solver as _p
from sionna.rt.utils.hashing import EdgeHasher, hash_fnv1a
_S = {}; ON = [False]; COUNT = dict(edge=0, joined=0)


def merge(a, inter, verts, objects, prims, tau, valid):
    """a (rx, tx, pol, path), inter, objects, prims (depth, rx, tx, path): rims of different faces of one box at one point -> one path"""
    on = valid & (inter == 8).any(0) & (np.abs(a) > 0).any(-2); i, j, p = np.nonzero(on)
    if not len(i): return a
    o = np.lexsort((tau[i, j, p], j, i)); i, j, p = i[o], j[o], p[o]; I, V, O, t = inter[:, i, j, p], verts[:, i, j, p], objects[:, i, j, p], tau[i, j, p] * seams.C0; e = (I == 8).argmax(0); face = prims[e, i, j, p].astype(np.int64) // 2; lab = np.arange(len(i)); off = I == 0
    for _ in range(2):
        for g in range(1, 5 * int(os.environ.get("UNION", "1")) + 1):
            if len(i) <= g: break
            x = np.flatnonzero((i[g:] == i[:-g]) & (j[g:] == j[:-g]) & (np.abs(t[g:] - t[:-g]) < 1e-4)); y = x + g
            x, y = (q[((I[:, x] == I[:, y]) & ((O[:, x] == O[:, y]) | off[:, x]) & ((np.abs(V[:, x] - V[:, y]).max(-1) < 5e-3) | off[:, x])).all(0)] for q in (x, y)); np.minimum.at(lab, y, lab[x])
    _, first = np.unique(np.stack([lab, face]), axis=1, return_index=True); n = np.bincount(lab[first], minlength=len(i)); m = first[n[lab[first]] > 1]
    if len(m):
        b = np.zeros((len(i), a.shape[2]), a.dtype); np.add.at(b, lab[m], a[i[m], j[m], :, p[m]]); a = a.copy(); q = np.flatnonzero(n[lab] > 1); a[i[q], j[q], :, p[q]] = 0; r = np.unique(lab[m]); a[i[r], j[r], :, p[r]] = b[r]; COUNT["joined"] += len(m) - len(r)
    COUNT["edge"] += len(i); return a


def switch(on):
    ON[0] = bool(on)
    if _S.get("done"): return
    _S["done"] = True; C = _g.SBCandidateGenerator; mat, key, call, app = C._sample_radio_material, EdgeHasher.__call__, _p.PathSolver.__call__, seams.apply

    def material(self, *a, **k): r = mat(self, *a, **k); _S["n"] = mi.Vector3f(r[2].n0); return r

    def edge_key(self, p1, p2):
        h = key(self, p1, p2)
        if not ON[0]: return h
        n = _S["n"]; q = lambda v: mi.UInt(dr.round(dr.abs(v) * 8)); return hash_fnv1a(q(n.x) + 16 * q(n.y) + 256 * q(n.z), h=h)

    def solve(self, *a, **k): r = call(self, *a, **k); _S["paths"] = r if ON[0] else None; return r

    def apply(a, inter, verts, objects, tau, valid, *r):
        a = app(a, inter, verts, objects, tau, valid, *r)
        if ON[0]: p, q = _S.pop("paths"), _S.pop("prims", None); a = merge(a, inter, verts, objects, np.asarray(p.primitives.numpy()).reshape(inter.shape) if q is None else q, tau, valid); del p      # prims: the triangles of all turns together (UNION in walk_hollow.py)
        return a
    C._sample_radio_material, EdgeHasher.__call__, _p.PathSolver.__call__, seams.apply = material, edge_key, solve, apply


if os.environ.get("RIM_PAIRS") == "1": switch(True)
