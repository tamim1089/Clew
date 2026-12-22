cd /home/hex/Clew; export OMP_NUM_THREADS=1 PYTHONPATH=sim:sim/lab VILLA=G502 HARD=1; O=results/oneside/around/v11; n=$1; shift
taskset -c 0 nice -n 10 .venv/bin/python -W ignore sim/lab/bare_house_score.py $1 > $O/$n.txt 2>&1 &
taskset -c 1 nice -n 10 .venv/bin/python -W ignore sim/lab/bare_house_walls.py $2 > $O/${n}_walls.txt 2>&1 &
wait; cat $O/$n.txt $O/${n}_walls.txt
