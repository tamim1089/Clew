# Wolf: cats on beds and sofas, on the card. First argument: folder with p4r_small.tgz, bat_movers_card.py, people_v4_run.py, wolf_cats_card.py, wolf_cats_card.sh. Second: work folder.
# No house trace is needed: the 13 points are one batch, and the same path file serves the detector. Can be started again: finished traces and runs are skipped. Prints END when done.
set -e -o pipefail; IN=$(realpath $1); W=${2:-/content/wolf_cats}; mkdir -p $W/new; [ -d $W/p4r/frozen_step2b ] || tar xzf $IN/p4r_small.tgz -C $W; X=$W/p4r/frozen_step2b
cp $IN/wolf_cats_card.py $IN/bat_movers_card.py $IN/people_v4_run.py $W/new/; cd $X; echo "93fc39bb9b13c67e68c029b1f088c131  sim/walk.py" | md5sum -c --quiet
export PYTHONPATH=$W/new:$X/sim:$X/sim/lab HARD=1 NOPEOPLE=1 OMP_NUM_THREADS=2 FLOOR=0
R="SHORT_BOUNCES=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 SPEC_TABLE=134217728 RAY_PASS=0.8 RAYS=8000000 DEPTH=8 MAX_PATHS=2240000 ANTS=1,5 NSPOT=8 NA=1 NB=16"
for v in G503 G504; do
  mkdir -p $W/movers_$v $W/out_$v
  [ -s $W/movers_$v/points.npz ] || env $R VILLA=$v MOVERS=$W/movers_$v python3 -W ignore $W/new/wolf_cats_card.py trace 2>&1 | grep -v "paths a link" | tail -6
  env VILLA=$v P4ROOT=$W/movers_$v MOVERS=$W/movers_$v OUT=$W/out_$v PANEL=one MOVE=measured BODY=-11 DRAWS=30 LIMIT_MIN=${LIMIT_MIN:-12} python3 -W ignore $W/new/wolf_cats_card.py run
done
cd $W && tar czf wolf_cats_home.tgz out_G503/marks.jsonl out_G503/table.md out_G504/marks.jsonl out_G504/table.md movers_G503/points.npz movers_G504/points.npz; ls -la wolf_cats_home.tgz; echo END
