# step 2, second half: how strong is a body from every place, G501 and G502, both floors, then ceiling against the number of places
echo "waiting for step 2"; while pgrep -f "cpu_jobs/.*people_step2b\.sh" >/dev/null; do sleep 3; done; date +%T
X=/content/p4r/frozen_step2b; cd $X; cp /content/clew/sim/lab/people_v4.py /content/clew/sim/lab/people_v4_cover.py /content/clew/sim/lab/people_v4_ceiling.py sim/lab/
export HARD=1 NOPEOPLE=1 T=60 PYTHONPATH=$X/sim:$X/sim/lab P4ROOT=/content/p4s3 OMP_NUM_THREADS=2; R=/content/out/results/oneside/around/people/v4/s3; mkdir -p $R
for v in G501 G502; do for f in 0 1; do t=$SECONDS; VILLA=$v FLOOR=$f flock /content/gpu_test.lock nice -n 10 python3 -W ignore sim/lab/people_v4_cover.py 2>&1 | tail -4; echo "COVER $v $f $((SECONDS - t)) s"; done; done
python3 sim/lab/people_v4_ceiling.py $R/cover_G50[12]_[01].npz; echo END
