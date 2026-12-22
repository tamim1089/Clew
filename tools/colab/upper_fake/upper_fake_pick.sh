# upper agent: fixed pick of the false echo places from the raw scans, processor only, one core, no card
set -e; cd /content/clew; export HARD=1 OMP_NUM_THREADS=1 PYTHONPATH=sim:sim/lab; O=/content/out/results/oneside/around/fake; mkdir -p $O; date
for v in G501 G502 G504; do VILLA=$v SIDE=west nice -n 10 python3 -W ignore sim/lab/fake_spots.py data/oneside $O/spots_$v.json; done; sha256sum $O/spots_*.json sim/lab/fake_spots.py; date; echo END
