o=$1; shift; [ -s data/oneside/around_people_$(echo "$*" | grep -oE 'VILLA=G[0-9]+' | cut -d= -f2).npz ] || { echo "$o no trace"; exit; }
env "$@" OUT3=/content/p3/test1/$o.jsonl python -W ignore sim/lab/$(echo "$*" | grep -oE "PROG=[a-z0-9_.]+" | cut -d= -f2 | grep . || echo people_v3.py) run > /content/p3/test1/$o.log 2>&1 || echo "$o FAILED $(tail -1 /content/p3/test1/$o.log)"
