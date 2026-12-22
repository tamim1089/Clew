# all runs on one frozen copy of the code, so no edit in between can change the result
X=/content/p4r/frozen; rm -rf $X; mkdir -p $X; cp -r /content/clew/sim $X/; mkdir -p $X/data/oneside; for d in /content/clew/*; do b=$(basename $d); [ $b = sim ] || [ $b = data ] || ln -s $d $X/$b; done
cd $X; md5sum sim/walk.py sim/seams.py sim/ray_share.py sim/edge_fix.py sim/villa.py sim/villa_real.py sim/lab/people_v4_paths.py sim/lab/people_v4_rays.py
export HARD=1 NOPEOPLE=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 PYTHONPATH=$X/sim:$X/sim/lab OMP_NUM_THREADS=2 VILLA=G501; o=/content/p4r/c; rm -rf $o; mkdir -p $o
r() { RAY_SHARE=$2 RAYS=$3 SEED=$4 python3 -W ignore sim/lab/people_v4_rays.py $o/$1.npz; }
r s1_16M 1 16000000 42; r s0_200k 0 200000 42; r s1_200k 1 200000 42; r s1_1M 1 1000000 42; r s1_2M 1 2000000 42; r s1_4M 1 4000000 42; r s1_8M 1 8000000 42; r s1_16M_seed7 1 16000000 7; r s1_4M_seed7 1 4000000 7; r s1_16M_again 1 16000000 42
python3 -W ignore sim/lab/people_v4_rays.py compare $o/s1_16M.npz $o/s1_16M_again.npz $o/s1_16M_seed7.npz $o/s0_200k.npz $o/s1_200k.npz $o/s1_1M.npz $o/s1_2M.npz $o/s1_4M.npz $o/s1_4M_seed7.npz $o/s1_8M.npz; md5sum sim/walk.py /content/clew/sim/walk.py; mkdir -p /content/out/results/oneside/around/people/v4/rays/c; cp $o/*.npz /content/out/results/oneside/around/people/v4/rays/c/; echo END
