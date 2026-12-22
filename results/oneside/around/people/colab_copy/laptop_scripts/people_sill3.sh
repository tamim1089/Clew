# how many image peaks of a body have a window sill edge among their strongest paths: G501 back 7.5 m, 41 spots, 16 antennas, 8 million rays, 1 x 16 a call, behind the common lock
echo "waiting for step 2"; while pgrep -f "cpu_jobs/.*people_step2b\.sh" >/dev/null; do sleep 5; done; echo "step 2 is over $(date +%T)"
exec 9>/content/p4r/sill3.lock; flock -n 9 || { echo "a second copy, stopped"; exit 0; }
X=/content/p4r/frozen_step2b; cd $X; cp /content/clew/sim/lab/people_v4_sill.py sim/lab/
export HARD=1 NOPEOPLE=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 PYTHONPATH=$X/sim:$X/sim/lab OMP_NUM_THREADS=2 SPEC_TABLE=134217728 RAY_PASS=0.8 RAYS=8000000 DEPTH=8 MAX_PATHS=2240000 VILLA=G501 FLOOR=0 NSPOT=0 PSIDE=back Q=7.5
flock /content/gpu_test.lock python3 -W ignore sim/lab/people_v4_sill.py /content/p4r/tones/sill_back.npz; echo END
