#!/bin/bash
# Both tests of method 5 on made-up walls, one after the other.
export OMP_NUM_THREADS=1 PYTHONPATH=sim:sim/lab; O=results/oneside/around/v9; mkdir -p $O; P="timeout 1200 taskset -c 0-2 nice -n 10 .venv/bin/python -W ignore"
$P sim/lab/lines5_place.py made > $O/made_place.txt 2>&1; echo "place exit $?"; cat $O/made_place.txt; $P sim/lab/lines5_family.py made > $O/made.txt 2>&1; echo "side exit $?"; cat $O/made.txt; date
