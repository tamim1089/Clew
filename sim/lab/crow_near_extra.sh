# Crow: extra runs for the two-round test. Run AFTER claude_people_near.sh, same two arguments (it reuses the traced paths, no new trace). Needs crow_near_moving.py in the input folder.
set -e; IN=$(realpath $1); W=${2:-/content/claude_people}; X=$W/p4r/frozen_step2b; cp $IN/crow_near_moving.py $W/new/; cd $X
export PYTHONPATH=$W/new:$X/sim:$X/sim/lab HARD=1 NOPEOPLE=1 OMP_NUM_THREADS=2 PLACES=32 P4ROOT=$W/paths PANEL=one MOVE=measured BODY=-11 FLOOR=0 CAP=9e9
part() { o=$W/out/$1; shift; py=$1; shift; [ -s $o ] && return; rm -f $W/part.jsonl; env "$@" OUT3=$W/part.jsonl python3 -W ignore $W/new/$py > $W/part.txt 2>&1 && mv $W/part.jsonl $o || tail -5 $W/part.txt; echo "$(date +%T) $(basename $o)"; }
for v in G502 G501; do
  part near_r1_60_${v}_0.jsonl people_v4_sum.py CASE=people DRAWS=27 T=60 LOW=2 VILLA=$v; part near_b10_r1_60_${v}_0.jsonl people_v4_sum.py CASE=people DRAWS=27 T=60 LOW=2 BOOST=10 VILLA=$v
  part near_b10_480_${v}_0.jsonl people_v4_sum.py CASE=people DRAWS=27 T=480 BOOST=10 VILLA=$v; part empty_60_${v}_0.jsonl people_v4_sum.py CASE=empty DRAWS=150 T=60 VILLA=$v
  part moving_120_${v}_0.jsonl crow_near_moving.py DRAWS=54 T=120 VILLA=$v
done; echo END
