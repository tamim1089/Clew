# one-way strengths from the stored paths, processor only
X=/content/p4r/frozen_step2b; M=/content/p4r/ow; mkdir -p $M; cp /content/clew/sim/lab/people_v4_oneway.py $M/; R=/content/out/results/oneside/around/people/v4/s3/oneway; mkdir -p $R; cd $X
for v in G501 G502; do CUDA_VISIBLE_DEVICES="" HARD=1 NOPEOPLE=1 VILLA=$v FLOOR=0 T=120 OMP_NUM_THREADS=2 P4ROOT=/content/p4s3 PYTHONPATH=$M:$X/sim:$X/sim/lab OUTG=$R/oneway_${v}_0.npz nice -n 10 python3 -W ignore $M/people_v4_oneway.py 2>&1 | tail -2; done; echo END
