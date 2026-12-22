# upper agent: second fixed pick, known copy depths left out, of the false echo places from the raw scans, processor only, one core, no card
set -e; cd /content/clew; export HARD=1 OMP_NUM_THREADS=1 PYTHONPATH=sim:sim/lab; O=/content/out/results/oneside/around/fake; mkdir -p $O; date
for v in G501 G502 G504; do VILLA=$v SIDE=west nice -n 10 python3 -W ignore sim/lab/fake_spots2.py data/oneside $O/spots2_$v.json; done; sha256sum $O/spots2_*.json sim/lab/fake_spots2.py; date; echo END
