# detector with all places added up: short trial for time and memory, then empty houses 120 s
exec 9>/content/p4r/sum1.lock; flock -n 9 || { echo "a second copy, stopped"; exit 0; }
X=/content/p4r/frozen_step2b; cd $X; cp /content/clew/sim/lab/people_v4_sum.py /content/clew/sim/lab/people_v4.py /content/clew/sim/lab/people_v4_run.py sim/lab/; export HARD=1 NOPEOPLE=1 PYTHONPATH=$X/sim:$X/sim/lab P4ROOT=/content/p4s3 OMP_NUM_THREADS=2 PLACES=32; R=/content/out/results/oneside/around/people/v4/s3/sum; mkdir -p $R
for T in 120 240; do for c in empty people; do T=$T VILLA=G501 FLOOR=0 CASE=$c DRAWS=3 START=9000 OUT3=/content/p4r/trial_$c_$T.jsonl flock /content/gpu_test.lock python3 -W ignore sim/lab/people_v4_sum.py 2>&1 | tail -3; done; done; echo END
