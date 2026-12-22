o=$1; shift; [ -s data/oneside/around_people_$(echo "$*" | grep -oE 'VILLA=G[0-9]+' | cut -d= -f2).npz ] || { echo "$o no trace"; exit; }
env "$@" OUT3=/content/p3/b1/$o.jsonl python -W ignore sim/lab/${PROG:-people_v3.py} run > /content/p3/b1/$o.log 2>&1 || echo "$o FAILED $(tail -1 /content/p3/b1/$o.log)"
