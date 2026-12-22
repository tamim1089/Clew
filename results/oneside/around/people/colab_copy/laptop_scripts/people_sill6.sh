# count of image peaks with a window sill edge among their strongest paths, last in my queue, 8 points a call, waits for memory without the lock
exec 9>/content/p4r/sill6.lock; flock -n 9 || { echo "a second copy, stopped"; exit 0; }
X=/content/p4r/frozen_step2b; cd $X; cp /content/clew/sim/lab/people_v4_sill.py /content/clew/sim/lab/people_v4_paths.py sim/lab/; echo 3584 > /content/p4r/room_mib
export HARD=1 NOPEOPLE=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 PYTHONPATH=$X/sim:$X/sim/lab OMP_NUM_THREADS=2 SPEC_TABLE=134217728 RAY_PASS=0.8 RAYS=8000000 DEPTH=8 MAX_PATHS=1200000 NB=8 ROOM_TRIES=10 VILLA=G501 FLOOR=0 NSPOT=0 PSIDE=back Q=7.5
for k in 1 2 3 4 5; do bash /content/clew/sim/lab/people_card.sh 3584 python3 -W ignore sim/lab/people_v4_sill.py /content/p4r/tones/sill_back.npz && break; echo "try $k gave up"; sleep 60; done; echo END
