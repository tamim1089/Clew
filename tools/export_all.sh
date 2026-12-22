#!/bin/bash
# Export every villa that has walls to app/villas (sources: tools/villa_sources.tsv), then write the list. Under a second per villa. Usage: tools/export_all.sh [villa to open first]
cd "$(dirname "$0")/.."; export OMP_NUM_THREADS=1
L=$(for f in results/oneside/around/page/first/G*.json; do b=$(basename $f .json); [[ $b == *_up ]] || echo $b; done; for v in ${EXTRA}; do echo $v; done)
taskset -c 0-2 nice -n 10 .venv/bin/python -W ignore tools/export_villa.py $(echo $L | tr ' ' '\n' | sort -u) || exit 1
python3 tools/villa_list.py $1
