# Wolf: the same with 32 million rays (ray test 16M, 32M, 32M other seed; tags keep the old names 4M, 8M, 8Mb). First argument: folder with p4r_small.tgz, wolf_people_far.py, wolf_far32.py, wolf_far32.sh. Second: work folder. Can be started again: finished files are skipped. Prints END when done.
set -e -o pipefail; IN=$(realpath $1); W=${2:-/content/wolf_far32}; mkdir -p $W/new; [ -d $W/p4r/frozen_step2b ] || tar xzf $IN/p4r_small.tgz -C $W; X=$W/p4r/frozen_step2b
cp $IN/wolf_people_far.py $IN/wolf_far32.py $W/new/; cd $X; echo "93fc39bb9b13c67e68c029b1f088c131  sim/walk.py" | md5sum -c --quiet
export PYTHONPATH=$W/new:$X/sim:$X/sim/lab HARD=1 NOPEOPLE=1 OMP_NUM_THREADS=2 FLOOR=0 SHORT_BOUNCES=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 SPEC_TABLE=134217728 RAY_PASS=0.8 RAYS=32000000 DEPTH=8 MAX_PATHS=2240000 ANTS=1,5 NSPOT=8 NA=1 NB=16
run() { python3 -W ignore $W/new/wolf_far32.py "$@" 2>&1 | grep -v "paths a link" | tail -14; }
for tag in 4M 8M 8Mb; do [ -s $W/conv_slim_$tag.npz ] || VILLA=G501 run convtrace $W $tag; done
[ -s $W/converge_G501.txt ] || VILLA=G501 run converge $W
for v in G501 G503; do [ -s $W/slim_$v.npz ] || VILLA=$v run trace $W; done
cd $W && tar czf wolf_far32_home.tgz slim_G501.npz slim_G503.npz converge_G501.txt; ls -la wolf_far32_home.tgz; cat converge_G501.txt; echo END
