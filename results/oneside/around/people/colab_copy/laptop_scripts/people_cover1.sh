# waits for the first traced floor (up to 25 min), checks it, then measures the coverage
cd /content/clew; export NOPEOPLE=1 T=60
for k in $(seq 100); do [ -s /content/p4/paths_G41_0.npz ] && break; sleep 15; done
tail -n 2 /content/p4/tr_G41_0.log
VILLA=G41 FLOOR=0 nice -n 10 python3 -W ignore sim/lab/people_v4_cover.py
