# check of the measured movement against a direct sum over paths; processor only, no card, about a minute
cd /content/clew; X=/content/p4r/frozen_step2b; mkdir -p /content/p4r/mt; for f in people_v4_run.py people_v4_movetest.py; do cp sim/lab/$f /content/p4r/mt/; done
CUDA_VISIBLE_DEVICES="" MOVE=measured HARD=1 NOPEOPLE=1 VILLA=G501 T=120 OMP_NUM_THREADS=2 P4ROOT=/content/p4s3 PYTHONPATH=/content/p4r/mt:$X/sim:$X/sim/lab nice -n 10 python3 -W ignore /content/p4r/mt/people_v4_movetest.py; echo END
