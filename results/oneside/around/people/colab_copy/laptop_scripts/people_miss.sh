# how many dB are missing for sitting and lying people, and what 600 s brings; one floor at a time, lock free between; the exact echo is checked again first (processor only)
exec 9>/content/p4r/miss.lock; flock -n 9 || { echo "a second copy, stopped"; exit 0; }
X=/content/p4r/frozen_step2b; M=/content/p4r/miss; mkdir -p $M; for f in people_v4_run.py people_v4_sum.py people_card.sh people_v4_movetest.py; do cp /content/clew/sim/lab/$f $M/; done; cd $X; export HARD=1 NOPEOPLE=1 PYTHONPATH=$M:$X/sim:$X/sim/lab P4ROOT=/content/p4s3 OMP_NUM_THREADS=2 PANEL=one MOVE=measured BODY=-11 PLACES=32; R=/content/out/results/oneside/around/people/v4/s3/miss; mkdir -p $R
CUDA_VISIBLE_DEVICES="" VILLA=G501 T=120 python3 -W ignore $M/people_v4_movetest.py | grep " 1.0 "
part() { o=$R/$1; shift; [ -s $o ] && return; rm -f /content/p4r/part_miss.jsonl; env "$@" OUT3=/content/p4r/part_miss.jsonl bash $M/people_card.sh 3000 python3 -W ignore $M/people_v4_sum.py > /content/p4r/miss_out.txt 2>&1 && mv /content/p4r/part_miss.jsonl $o; echo "$(date +%T) $(basename $o) $(tail -1 /content/p4r/miss_out.txt | cut -c1-170)"; }
P="POSTS=sitting,lying CASE=people DRAWS=12 FLOOR=0"
for b in 10 20 15 5; do for v in G502 G501; do part b${b}_120_${v}_0.jsonl $P BOOST=$b T=120 VILLA=$v; done; done; echo "dB ready"
part b0_120_G502_0.jsonl $P T=120 VILLA=G502; part b0_600_G502_0.jsonl $P T=600 VILLA=G502 CAP=2.6e9; part empty_600_G502_0.jsonl CASE=empty DRAWS=150 FLOOR=0 T=600 VILLA=G502 CAP=2.6e9; echo END
