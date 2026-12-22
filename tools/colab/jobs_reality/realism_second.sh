# realism agent, second test of the wall table: solver runs only, 4 at a time, one core each, in a folder of its own
W=/content/realism_second; O=/content/out/results/oneside/around/profile/edge_second; mkdir -p $W/tmp $O; cp -r sim $W/; cd $W; readlink -f .; readlink -f sim
gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC sim/lab/fdtd2.c -o sim/lab/fdtd2.so || exit 1
export OMP_NUM_THREADS=1 PYTHONPATH=$W/sim:$W/sim/lab TMPDIR=$W/tmp CELL=.0025 OUT=$O
{ for a in -12 -4 4 7 -10 -6 6 9; do for m in 0 1; do echo "sim/lab/edge_table.py run in10 $m $a"; done; done; for i in 62 65 68 71 74 77 80 83 63 66 69 72 75 78 81 84; do echo "sim/lab/field_cases.py field $i"; done; } | xargs -P 4 -L 1 python3 -W ignore
cp tmp/fld_second* $O/; ls $O | wc -l; echo ALLDONE
