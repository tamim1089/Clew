# realism agent: free sheet ends from the full field solver, 4 at a time, one core each
W=/content/realism_edge; mkdir -p $W /content/out/results/oneside/around/profile/edge_table; cp sim/lab/fdtd2.c sim/lab/edge_table.py sim/lab/edge_table_mats.json $W/; cd $W; readlink -f .; nproc
gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC fdtd2.c -o fdtd2.so || exit 1
export FDTD=$W/fdtd2.so OMP_NUM_THREADS=1 OUT=/content/out/results/oneside/around/profile/edge_table
time python3 edge_table.py run wood2 0 25
python3 edge_table.py list | grep -v "^wood2 0 25$" | xargs -P 4 -L 1 python3 edge_table.py run
echo ALLDONE
