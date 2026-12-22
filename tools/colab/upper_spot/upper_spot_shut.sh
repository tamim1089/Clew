# upper agent: bright spot G502 west, view from above, shut, processor only, one core, own folder, about 7 minutes
D=/content/upper_spot_shut; mkdir -p $D/sim $D/data/oneside $D/results; [ "$(readlink -f $D/sim)" = "$D/sim" ] || exit 1; cp -r /content/clew/sim/. $D/sim/; cd $D; sha256sum sim/lab/cross6.py sim/lab/spot_west.py sim/lab/fdtd2.c sim/hard_numbers.json sim/villa_real.py | cut -c1-16,65-; gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC sim/lab/fdtd2.c -o $D/fdtd2.so || exit 1
export VILLA=G502 HARD=1 FDTD=$D/fdtd2.so OMP_NUM_THREADS=1 PYTHONPATH=sim:sim/lab; O=/content/out/results/oneside/around/v10/spot; mkdir -p $O; uptime
nice -n 10 python3 -W ignore sim/lab/spot_west.py run shut 4.0,5.5 $O; date; echo END
