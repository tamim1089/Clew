# walls agent: method 6 judge, G501, view from above, senders 0,4,6, processor only, own folder
D=/content/walls_crossb_0; mkdir -p $D/sim $D/data/oneside $D/results; [ "$(readlink -f $D/sim)" = "$D/sim" ] || exit 1; cp -r /content/clew/sim/. $D/sim/; cd $D; sha256sum sim/lab/cross6.py sim/lab/fdtd2.c sim/hard_numbers.json sim/villa_real.py | cut -c1-16,65-; gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC sim/lab/fdtd2.c -o $D/fdtd2.so || exit 1
export VILLA=G501 HARD=1 FDTD=$D/fdtd2.so OMP_NUM_THREADS=1 PYTHONPATH=sim:sim/lab; O=/content/out/results/oneside/around/v10/cross_G501; mkdir -p $O; uptime
for kind in air shut; do nice -n 10 python3 -W ignore sim/lab/cross6.py run $kind 0,4,6 $O; done; date; echo END
