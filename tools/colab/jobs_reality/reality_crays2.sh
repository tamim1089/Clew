mkdir -p /content/rd; cd /content/rd; rm -f *.py
cat > corner_rays.py <<'EOF_RD'
"""Does the strength of a box corner depend on the number of rays? Wooden and metal box (0.6 m, 1.8 m high) 6 m from the sender, corner in front, through run_window with depth 3; how many corner points have both rims, one or none, and the summed corner echo. Simulated.
Second part: G501 back, the share of box corner points with both rims, for each number of rays."""
import os, sys; os.environ.update(VILLA="G501", HARD="1", SIDE="back", ELEMENT="iso", FAST="1", HOLLOW="0"); sys.path[:0] = ["sim", "sim/lab"]; os.environ.update(EDGE_MIX="2", JOINTS="1", RIM_PAIRS="1"); import numpy as np, walk_hollow as K, around as A, mitsuba as mi, sionna.rt, ray_share, seam_rays, s_fix, edge_fix, edge_mix, joints, rim_pairs as P, seams, drjit as dr, gc; from e3_scene import write_ply, box_quads
K.PANEL_W = 99; K.COUPLING_RESIDUAL_DB = -300; OUT = "/tmp/claude-1000/s/314614984985/scratchpad/crays" if os.path.isdir("/home/hex") else "/content/crays"; os.makedirs(OUT + "/meshes", exist_ok=True); got = {}; real = P.merge
def merge(a, inter, verts, objects, prims, tau, valid): got.update(before=a.copy(), inter=inter.copy(), verts=verts.copy(), obj=objects.copy(), prim=prims.copy(), valid=valid.copy(), tau=tau.copy()); b = real(a, inter, verts, objects, prims, tau, valid); got["after"] = b; return b
P.merge = merge
def count():
    """Edge points on lines shared by two faces: path pairs found together"""
    k = got["inter"]; on = got["valid"] & (k == 8).any(0) & (np.abs(got["before"]) > 0).any(-2); i, j, p = np.nonzero(on); two = (np.abs(got["after"][i, j, :, p]) != np.abs(got["before"][i, j, :, p])).any(1); lost = two & (np.abs(got["after"][i, j, :, p]) == 0).all(1); return len(i), int(two.sum()), int(lost.sum())
for m in ("door_wood", "itu_metal"):
    o = {"box": dict(mat=m, t=.02 if m[0] == "d" else .002, eps=1., axis="y", grp=None)}; write_ply(f"{OUT}/meshes/box.ply", box_quads(-.6, 0, 0, .6, 0, 1.8)); open(f"{OUT}/s.xml", "w").write('<scene version="2.1.0">\n<bsdf type="itu-radio-material" id="ph"><string name="type" value="wood"/><float name="thickness" value="0.03"/></bsdf>\n<shape type="ply" id="box"><string name="filename" value="meshes/box.ply"/><boolean name="face_normals" value="true"/><ref id="ph" name="bsdf"/></shape>\n</scene>')
    for n in (20000, 100000, 500000, 2000000, 8000000)[:int(os.environ.get("STEPS", "4"))]:
        v = []; c = []
        for s in (42, 43, 44):
            K.SEED = s; gc.collect(); dr.flush_malloc_cache(); K.run_window(f"{OUT}/s.xml", o, [(3., -5., 1.2, "p")], [(3. + u, -5., 1.3, "p") for u in (.2, .5, .8, 1.1)], 3, n); k = got["inter"]; at = (np.abs(got["verts"][0, ..., 0]) < 1e-3) & (np.abs(got["verts"][0, ..., 1]) < 1e-3) & (k[0] == 8) & (k[1:] == 0).all(0) & got["valid"]; v.append(20 * np.log10(np.sqrt((np.abs((got["after"][..., 0, :] * at).sum(-1)) ** 2).mean()) + 1e-15)); c.append((int(at.sum()), count()[2]))
        print(f"{m:10s} {n:>9,} rays: front corner echo {', '.join(f'{x:.2f}' for x in v)} dB (3 seeds) | rims found at it (8 = both, for 4 receivers) {[x[0] for x in c]}", flush=True)
if os.environ.get("VILLA_PART", "1") == "1":
    xml, objs = K.build("A_bnd"); D = A.DIST; K.YAW_DEG = A.YAW["back"]
    for n in (200000, 2000000, 8000000)[:int(os.environ.get("STEPS", "4")) - 2]:
        gc.collect(); dr.flush_malloc_cache(); K.SEED = 42; K.run_window(xml, objs, [(*p, "p") for p in A.to_house("back", [(6.1, -D, 2.)])], [(*p, "p") for p in A.to_house("back", [(6 + u, -D, 2.) for u in np.linspace(-.8, .8, 9)])], 8, n)
        k, V_, Pm, O = got["inter"], got["verts"], got["prim"], got["obj"]; on = got["valid"] & (k == 8).any(0) & (np.abs(got["before"]) > 0).any(-2); i, j, p = np.nonzero(on); d = (k[:, i, j, p] == 8).argmax(0); pt = V_[d, i, j, p]; name = {int(q): None for q in np.unique(O)}; print(f"G501 back x 6.1, {n:>9,} rays: edge paths {len(i)}, changed by joining {count()[1]}, second rims taken in {count()[2]}", flush=True)
EOF_RD
cd /content/ct3; export RAY_PASS=0.8 SPEC_TABLE=134217728 FB_DB=20 DIFFRACTION=1 OMP_NUM_THREADS=2 STEPS=5 PYTHONPATH=sim:sim/lab; flock /content/gpu_test.lock bash -c 'until [ $(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits) -gt 6000 ]; do sleep 5; done; exec "$@"' x python3 -W ignore /content/rd/corner_rays.py 2>&1 | tee /content/out/results/oneside/around/profile/corner_rays.txt & P=$!
while kill -0 $P 2>/dev/null; do u=$(nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader,nounits | awk -F', ' -v p="$(pgrep -f '/content/rd/corner_rays.py' | tr '\n' ' ')" 'BEGIN{n=split(p,q," "); for(i in q) k[q[i]]=1} k[$1]{print $2}' | sort -n | tail -1); [ "${u:-0}" -gt 5000 ] && { echo "over 5000 MiB, I stop myself"; kill $(pgrep -f '/content/rd/corner_rays.py'); }; sleep 1; done; echo END
