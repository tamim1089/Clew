# Wolf: far people trace, aimed, even coin, 2 turns joined. First argument: folder with p4r_small.tgz, wolf_people_far.py, wolf_far_aim.py, wolf_far_aim.sh, aim_rays.py, fast_sum.py, rim_pairs.py, lynx_split_trace.py. Second: work folder.
# Seed test first; over the frozen line the job ends with an error and no house is traced. Main case (both units past one end) before the 12 places. Prints END.
set -e -o pipefail; IN=$(realpath $1); W=${2:-/content/wolf_even}; mkdir -p $W/new $W/out; [ -d $W/p4r/frozen_step2b ] || tar xzf $IN/p4r_small.tgz -C $W; X=$W/p4r/frozen_step2b
cp $IN/wolf_people_far.py $IN/wolf_far_aim.py $IN/aim_rays.py $IN/fast_sum.py $IN/rim_pairs.py $IN/lynx_split_trace.py $W/new/; cd $X; echo "93fc39bb9b13c67e68c029b1f088c131  sim/walk.py" | md5sum -c --quiet
export PYTHONPATH=$W/new:$X/sim:$X/sim/lab HARD=1 NOPEOPLE=1 OMP_NUM_THREADS=2 FLOOR=0 SHORT_BOUNCES=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 SPEC_TABLE=134217728 RAY_PASS=0.8 RAYS=8000000 DEPTH=8 MAX_PATHS=2240000 ANTS=1,5 NSPOT=8 NA=1 NB=16 AIM=0.9 EVEN=1 UNION=2 TOP=300
run() { python3 -W ignore $W/new/wolf_far_aim.py "$@" > $W/last.log 2>&1 || { grep -v "paths a link" $W/last.log | tail -15; return 1; }; grep -v "paths a link" $W/last.log | tail -4; }
aimed() { grep "aimed rays" $W/last.log && grep "joined turns" $W/last.log || { echo "rays were NOT aimed or not joined, stopping"; exit 1; }; }
for tag in a b; do [ -s $W/conv_slim_$tag.npz ] || { VILLA=G501 run convtrace $W $tag; aimed; }; done
VILLA=G501 run converge $W
for v in G501 G503; do [ -s $W/slim_lynx_$v.npz ] || { VILLA=$v run lynxbody $W; aimed; }; done
for v in G501 G503; do
  [ -s $W/slim_$v.npz ] || { VILLA=$v run trace $W; aimed; }
  [ -s $W/out/split_${v}_split.npz ] || { VILLA=$v run lynxwall $W/out; grep "^row" $W/last.log > $W/split_levels_$v.txt; }
done
cd $W && tar czf wolf_even_home.tgz slim_G50*.npz slim_lynx_G50*.npz out/split_G50*.npz split_levels_G50*.txt converge_G501.txt; ls -la wolf_even_home.tgz; echo END
