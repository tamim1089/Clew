# walls agent: method 6 judge, G501 shut senders 0,1,2,3,4,5,6,7,8, view from above, processor only, one core, own folder. May be stopped any time if the scans need the processor.
D=/content/walls_crossc_0; mkdir -p $D/sim $D/data/oneside $D/results; [ "$(readlink -f $D/sim)" = "$D/sim" ] || exit 1; cp -r /content/clew/sim/. $D/sim/; cd $D; sha256sum sim/lab/cross6.py sim/lab/fdtd2.c sim/hard_numbers.json sim/villa_real.py | cut -c1-16,65-; gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC sim/lab/fdtd2.c -o $D/fdtd2.so || exit 1
export VILLA=G501 HARD=1 FDTD=$D/fdtd2.so OMP_NUM_THREADS=1 PYTHONPATH=sim:sim/lab; O=/content/out/results/oneside/around/v10/cross_G501; mkdir -p $O; uptime
nice -n 10 python3 -W ignore sim/lab/cross6.py shared $O
nice -n 10 python3 -W ignore sim/lab/cross6.py run shut 0,1,2,3,4,5,6,7,8 $O; date; echo END
