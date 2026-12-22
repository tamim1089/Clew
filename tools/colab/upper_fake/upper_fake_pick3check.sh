# upper agent: check of the third pick with the real scan given as its own shell: nothing may come out. Processor only, one core, no card
cd /content/clew; export HARD=1 OMP_NUM_THREADS=1 PYTHONPATH=sim:sim/lab VILLA=G502 SIDE=west; mkdir -p /content/upper_fake/self; for s in west east back; do ln -sf /content/clew/data/oneside/walk_A_bnd_h_${s}_vG502.npz /content/upper_fake/self/; done
nice -n 10 python3 -W ignore sim/lab/fake_spots3.py data/oneside /content/upper_fake/self/out.json /content/upper_fake/self ""; date; echo END
