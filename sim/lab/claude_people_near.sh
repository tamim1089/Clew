# People at 1.0 m from the house. Needs a GPU with torch and sionna 2.2.1. First argument: folder that holds p4r_small.tgz, claude_people_near.py and people_v4_run.py, people_v4_sum.py (today's). Second: work folder.
# Everything is skipped if it is already there, so it can be started again. Prints END when done.
set -e; IN=$(realpath $1); W=${2:-/content/claude_people}; mkdir -p $W/paths $W/out $W/new; [ -d $W/p4r/frozen_step2b ] || tar xzf $IN/p4r_small.tgz -C $W; X=$W/p4r/frozen_step2b
cp $IN/claude_people_near.py $IN/people_v4_run.py $IN/people_v4_sum.py $W/new/; cd $X; echo "93fc39bb9b13c67e68c029b1f088c131  sim/walk.py" | md5sum -c --quiet
export PYTHONPATH=$W/new:$X/sim:$X/sim/lab HARD=1 NOPEOPLE=1 OMP_NUM_THREADS=2 PLACES=32
for v in G502 G501; do o=$W/paths/paths_${v}_0.npz; [ -s $o ] || env NEAR=1.0 VILLA=$v FLOOR=0 OUTDIR=$W/paths SHORT_BOUNCES=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 SPEC_TABLE=134217728 RAY_PASS=0.8 RAYS=8000000 DEPTH=8 MAX_PATHS=2240000 ANTS=1,5 NSPOT=8 NA=1 NB=16 python3 -W ignore $W/new/claude_people_near.py 2>&1 | grep -v "paths a link" | tail -5; ls -la $o; done
export P4ROOT=$W/paths PANEL=one MOVE=measured BODY=-11 FLOOR=0 CAP=9e9
part() { o=$W/out/$1; shift; [ -s $o ] && return; rm -f $W/part.jsonl; env "$@" OUT3=$W/part.jsonl python3 -W ignore $W/new/people_v4_sum.py > $W/part.txt 2>&1 && mv $W/part.jsonl $o || tail -5 $W/part.txt; echo "$(date +%T) $(basename $o) $(tail -1 $W/part.txt | cut -c1-170)"; }
for v in G502 G501; do
  part empty_120_${v}_0.jsonl CASE=empty DRAWS=150 T=120 VILLA=$v; part near_120_${v}_0.jsonl CASE=people DRAWS=27 T=120 VILLA=$v
  part near_b10_120_${v}_0.jsonl CASE=people DRAWS=27 T=120 BOOST=10 VILLA=$v
  part empty_480_${v}_0.jsonl CASE=empty DRAWS=75 T=480 VILLA=$v; part near_480_${v}_0.jsonl CASE=people DRAWS=27 T=480 VILLA=$v
  part cat_120_${v}_0.jsonl CASE=cat DRAWS=27 T=120 VILLA=$v
done; echo END
