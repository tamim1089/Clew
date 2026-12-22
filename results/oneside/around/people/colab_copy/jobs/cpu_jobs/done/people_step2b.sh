# step 2: G501 and G502, both floors, 32 places, 8 spots a floor, 2 of 8 antennas, all five marks and short_bounces 1; one floor per turn of the common lock, 1 x 16 a call, 4.5 GB of room before every call (in the tracer)
exec 9>/content/p4r/step2b.lock; flock -n 9 || { echo "a second copy, stopped"; exit 0; }
X=/content/p4r/frozen_step2b; rm -rf $X; mkdir -p $X/data/oneside; cp -r /content/clew/sim $X/; for d in /content/clew/*; do b=$(basename $d); [ $b = sim ] || [ $b = data ] || ln -s $d $X/$b; done; cd $X; tar xzf /content/clew/sim/lab/people_sim.tgz
md5sum -c --quiet <<'M' && echo "same simulator files as the laptop" || { echo "SIMULATOR FILES DIFFER"; echo END; exit 1; }
93fc39bb9b13c67e68c029b1f088c131  sim/walk.py
9284f07673be00b72aeddf186124998f  sim/hollow_rims.py
5b296a38c4d03ff970cd5556c5f53626  sim/hollow.py
473d69827d654b0d096a42c448f21ca1  sim/joints.py
c1f95c602947f0ac1ca4a9af6ea18df4  sim/rim_pairs.py
d335d5888c03e4429437a69d06fbafce  sim/seams.py
cfae36a27d5eafd8987e5ac3d4edb783  sim/seam_rays.py
81528e62de3742a3e87c660d16235b77  sim/s_fix.py
59925ed10a74d93884923aa11dc50f70  sim/edge_mix.py
c44594c091bb45b72b1d621492c9408d  sim/edge_fix.py
ce9d6cf7e8ed605c84d665be9bd057b1  sim/ray_share.py
9d463c925dd07f8631253f9d349aad18  sim/fast_sum.py
3aa6a97d054309fbd6c7d557f308f870  sim/villa.py
6c3734fcf4681ad3ea1d3dc1f6418234  sim/villa_real.py
M
export SHORT_BOUNCES=1 HARD=1 NOPEOPLE=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 PYTHONPATH=$X/sim:$X/sim/lab OMP_NUM_THREADS=2 SPEC_TABLE=134217728 RAY_PASS=0.8 RAYS=8000000 DEPTH=8 MAX_PATHS=2240000 OUTDIR=/content/p4s3 ANTS=1,5 NSPOT=8 NA=1 NB=16; mkdir -p $OUTDIR
for v in G501 G502; do for f in 0 1; do o=$OUTDIR/paths_${v}_$f.npz; [ -s $o ] && continue; t=$SECONDS; VILLA=$v FLOOR=$f flock /content/gpu_test.lock python3 -W ignore sim/lab/people_v4_paths.py 2>&1 | grep --line-buffered -v "paths a link" || echo "FAILED $v $f"; echo "DONE $v $f $((SECONDS - t)) s with waiting for the lock"; done; done; echo END
