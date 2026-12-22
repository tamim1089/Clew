#!/bin/bash
# G503 with all simulator repairs since 10:36 together (edges and short bounces; look 1) against the form before them in data/old_sheet_edges (look 2), back, west, east. Comparison only, never a score. Rule frozen, learned on the new G502.
for s in back west east; do echo; echo "=== $s: look 1 = all simulator repairs since 10:36 together, look 2 = before them"; LIST=1 CLEAN=1 OMP_NUM_THREADS=1 PYTHONPATH=sim:sim/lab taskset -c 0-2 nice -n 10 .venv/bin/python -W ignore sim/lab/lines4_echo_seed.py results/oneside/around/profile data/old_sheet_edges/profile G503 $s G502; done
