cd /content/clew; export NOPEOPLE=1 T=60 VILLA=G41 FLOOR=0 DRAWS=12; o=/content/out/results/oneside/around/people/v4/a; mkdir -p $o
for k in $(seq 150); do [ -s /content/p4/paths_G41_0.npz ] && break; sleep 15; done
for p in 10 16 28; do PLACES=$p OUT3=$o/G41_0_$p.jsonl nice -n 10 python3 -W ignore sim/lab/people_v4_run.py; done
nice -n 10 python3 -W ignore sim/lab/people_v4_score.py $o/*.jsonl
