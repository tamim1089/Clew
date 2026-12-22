# Bat: movers and poses on the card. Same folders as claude_people_near.sh. First argument: folder that holds p4r_small.tgz, bat_movers_card.py, claude_people_near.py, people_v4_run.py, people_v4_sum.py. Second: work folder.
# Can be started again: finished traces and finished draws are skipped. Prints END when done.
set -e -o pipefail; IN=$(realpath $1); W=${2:-/content/bat_movers}; mkdir -p $W/paths $W/movers $W/out $W/new; [ -d $W/p4r/frozen_step2b ] || tar xzf $IN/p4r_small.tgz -C $W; X=$W/p4r/frozen_step2b
cp $IN/bat_movers_card.py $IN/claude_people_near.py $IN/people_v4_run.py $IN/people_v4_sum.py $W/new/; cd $X; echo "93fc39bb9b13c67e68c029b1f088c131  sim/walk.py" | md5sum -c --quiet
export PYTHONPATH=$W/new:$X/sim:$X/sim/lab HARD=1 NOPEOPLE=1 OMP_NUM_THREADS=2 VILLA=G502 FLOOR=0
R="SHORT_BOUNCES=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 SPEC_TABLE=134217728 RAY_PASS=0.8 RAYS=8000000 DEPTH=8 MAX_PATHS=2240000 ANTS=1,5 NSPOT=8 NA=1 NB=16"
[ -s $W/paths/paths_G502_0.npz ] || env $R NEAR=1.0 OUTDIR=$W/paths python3 -W ignore $W/new/claude_people_near.py 2>&1 | grep -v "paths a link" | tail -5
[ -s $W/movers/points.npz ] || env $R MOVERS=$W/movers python3 -W ignore $W/new/bat_movers_card.py trace 2>&1 | grep -v "paths a link" | tail -8
env P4ROOT=$W/paths MOVERS=$W/movers OUT=$W/out PANEL=one MOVE=measured BODY=-11 python3 -W ignore $W/new/bat_movers_card.py run
ls -la $W/out; echo END
