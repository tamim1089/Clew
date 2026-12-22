cd /content/clew; while pgrep -f "people_v4_rays.py /content" >/dev/null; do sleep 3; done
export HARD=1 NOPEOPLE=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 PYTHONPATH=sim:sim/lab OMP_NUM_THREADS=2 VILLA=G501; o=/content/p4r
r() { RAY_SHARE=$2 RAYS=$3 SEED=$4 python3 -W ignore sim/lab/people_v4_rays.py $o/$1.npz; }
r s1_16M 1 16000000 42; r s1_4M_seed7 1 4000000 7; r s1_8M 1 8000000 42
python3 -W ignore sim/lab/people_v4_rays.py compare $o/s1_16M.npz $o/s0_200k.npz $o/s1_200k.npz $o/s1_1M.npz $o/s1_4M.npz $o/s1_4M_seed7.npz $o/s1_8M.npz; cp $o/*.npz /content/out/results/oneside/around/people/v4/rays/; echo END
