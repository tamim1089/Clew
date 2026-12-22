# size of the edge factor per tone on one-way links, all repairs, G501 back and west, 41 spots, 8 million rays, 1 x 16 a call, 6 GB free before every call
exec 9>/content/p4r/tones2.lock; flock -n 9 || { echo "a second copy, stopped"; exit 0; }
X=/content/p4r/frozen_tones; rm -rf $X; mkdir -p $X/data/oneside; cp -r /content/clew/sim $X/; for d in /content/clew/*; do b=$(basename $d); [ $b = sim ] || [ $b = data ] || ln -s $d $X/$b; done; cd $X; tar xzf /content/clew/sim/lab/people_sim.tgz
md5sum -c --quiet <<'M' && echo "same simulator files as the laptop" || { echo "SIMULATOR FILES DIFFER from the laptop"; echo END; exit 1; }
8ac59b91168330fceb546f7432ebaa12  sim/walk.py
5691dc594c2b06f92c94c3ca591c4d17  sim/hollow_rims.py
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
export HARD=1 NOPEOPLE=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 PYTHONPATH=$X/sim:$X/sim/lab OMP_NUM_THREADS=2 VILLA=G501 SPEC_TABLE=134217728 RAY_PASS=0.8 RAYS=8000000 DEPTH=8 MAX_PATHS=2240000; mkdir -p /content/p4r/tones
for c in "back 7.5" "west 6.1"; do set -- $c; echo "SIDE $1 $2"; PSIDE=$1 Q=$2 python3 -W ignore sim/lab/people_v4_tones.py /content/p4r/tones/$1.npz; done; echo END
