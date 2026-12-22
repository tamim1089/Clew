# how many image peaks of a body have a window sill edge among their strongest paths: G501 back 7.5 m, 41 spots, 16 antennas, 8 million rays, 1 x 16 a call, behind the common lock
for q in $(pgrep -f "cpu_jobs/done/people_sill4\.sh"); do kill $q; done; for q in $(pgrep -f "people_v4_sill.py"); do kill $q; done; sleep 3; echo 3584 > /content/p4r/room_mib
exec 9>/content/p4r/sill5.lock; flock -n 9 || { echo "a second copy, stopped"; exit 0; }
X=/content/p4r/frozen_step2b; cd $X; cp /content/clew/sim/lab/people_v4_sill.py sim/lab/
export HARD=1 NOPEOPLE=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 PYTHONPATH=$X/sim:$X/sim/lab OMP_NUM_THREADS=2 SPEC_TABLE=134217728 RAY_PASS=0.8 RAYS=8000000 DEPTH=8 MAX_PATHS=1200000 NB=8 ROOM_FILE=/content/p4r/room_mib VILLA=G501 FLOOR=0 NSPOT=0 PSIDE=back Q=7.5
flock /content/gpu_test.lock python3 -W ignore sim/lab/people_v4_sill.py /content/p4r/tones/sill_back.npz; echo END
