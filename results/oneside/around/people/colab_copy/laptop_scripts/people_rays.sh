cd /content/clew; mkdir -p /content/p4/few_rays /content/p4r; while pgrep -f "lab/people_v[34]_paths.py" >/dev/null; do sleep 5; done
mv /content/p4/*.npz /content/p4/few_rays/ 2>/dev/null; ls -la /content/p4/few_rays; nvidia-smi --query-gpu=memory.used --format=csv,noheader
export HARD=1 NOPEOPLE=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 PYTHONPATH=sim:sim/lab OMP_NUM_THREADS=2 VILLA=G501; o=/content/p4r
r() { [ -s $o/$1.npz ] || RAY_SHARE=$2 RAYS=$3 python3 -W ignore sim/lab/people_v4_rays.py $o/$1.npz; }
r s0_200k 0 200000; r s1_200k 1 200000; r s1_4M 1 4000000; r s1_1M 1 1000000; r s1_2M 1 2000000; r s1_500k 1 500000; r s0_4M 0 4000000
python3 -W ignore sim/lab/people_v4_rays.py compare $o/s1_4M.npz $o/s0_200k.npz $o/s1_200k.npz $o/s1_500k.npz $o/s1_1M.npz $o/s1_2M.npz $o/s0_4M.npz; mkdir -p /content/out/results/oneside/around/people/v4/rays; cp $o/*.npz /content/out/results/oneside/around/people/v4/rays/; echo END
