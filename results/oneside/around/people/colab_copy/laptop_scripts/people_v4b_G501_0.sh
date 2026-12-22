cd /content/clew; export NOPEOPLE=1 T=60 HARD=1 PYTHONPATH=sim:sim/lab VILLA=G501 FLOOR=0; R=/content/out/results/oneside/around/people/v4; mkdir -p $R/b
nice -n 10 python3 -W ignore sim/lab/people_v4_cover.py && echo COVER
for p in 32 16 10 24; do PLACES=$p DRAWS=20 OUT3=$R/b/G501_0_$p.jsonl nice -n 10 python3 -W ignore sim/lab/people_v4_run.py; done
nice -n 10 python3 -W ignore sim/lab/people_v4_score.py $R/b/G501_0_*.jsonl; echo END
