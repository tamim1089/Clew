#!/bin/bash
# Run one heavy command on one of the three cores this project may use; waits for a free one. Usage: tools/slot.sh <command...>     (one process per call, so 3 at most run at once)
D=/tmp/clew_slots; mkdir -p $D; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
while :; do for c in 0 1 2; do exec 9>$D/$c; if flock -n 9; then taskset -c $c nice -n 19 "$@"; exit $?; fi; done; sleep 0.5; done
