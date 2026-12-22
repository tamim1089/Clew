# realism agent: end my own first job (its pid list only: programs whose folder is /content/realism_edge), then the rest in a new order
for i in $(pgrep -x xargs) $(pgrep -f "edge_table.py run"); do [ "$(readlink -f /proc/$i/cwd)" = /content/realism_edge ] && kill $i; done; sleep 2
W=/content/realism_edge; cp sim/lab/edge_table.py $W/; cd $W; export FDTD=$W/fdtd2.so OMP_NUM_THREADS=1 OUT=/content/out/results/oneside/around/profile/edge_table
python3 edge_table.py list | wc -l
python3 edge_table.py list | xargs -P 4 -L 1 python3 edge_table.py run
echo ALLDONE
