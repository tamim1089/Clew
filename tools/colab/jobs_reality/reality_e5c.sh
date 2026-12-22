export WAIT=3000 LIST='
west G501 auto west v2
east G501 auto east v2
back G501 auto back v2
west G502 auto west v2
east G502 auto east v2
back G502 auto back v2
west G503 auto west v2
east G503 auto east v2
back G503 auto back v2
west G504 auto west v2
east G504 auto east v2
back G504 auto back v2
'
# Clean raw scans (sim/lab/echo5b.py) and make their strict and soft maps. LIST has one line per scan: <scan kind> <villa> <garden wall m or auto> <neighbour m, or side for auto> <set name>
# Waits up to WAIT seconds for a scan that is not there yet. Results: /content/out/results/oneside/around/echo5/<set>/{strict,soft,depth}
cd /content/clew; export OUT=/content/out/results/oneside/around/echo5 WAIT=${WAIT:-0} OMP_NUM_THREADS=2; mkdir -p $OUT
one() { k=$1; v=$2; g=$3; n=$4; t=$5; f=data/oneside; m=${k%real}; e=A_bnd_h_${m}E5${t}_v$v; O=$OUT/$t; o=spray_${v}_h_${m}_cf0.3_rep.bin; mkdir -p $O/strict $O/soft $O/depth; [ -s $O/soft/$o ] && return 0
 s=0; until [ -s $f/walk_A_bnd_h_${k}_v$v.npz ]; do [ $s -ge $WAIT ] && { echo "$k $v not there"; return 0; }; sleep 10; s=$((s+10)); done
 VILLA=$v HARD=1 python3 -W ignore sim/lab/${E5:-echo5b}.py $f/walk_A_bnd_h_${k}_v$v.npz $f/walk_$e.npz $g $n > $O/depth/${k}_$v.txt 2>&1 || { echo "$k $v echo5 FAILED"; return 0; }
 python3 -W ignore sim/lab/split_rows.py $f/walk_$e.npz; C=$(ls $f/walk_${e}_p*.npz | sed -E 's#.*/walk_(.*)\.npz#\1#' | paste -sd,)
 WALK_Y=-1.8 VILLA=$v HARD=1 CASES=$C OUTTAG=_h_E5$t$k python3 -W ignore sim/lab/audit4_map2.py > /dev/null 2> $O/depth/${k}_$v.err && rm -f $O/depth/${k}_$v.err || { echo "$k $v map FAILED"; return 0; }
 mv app/data/spray_${v}_h_E5$t${k}_cf0.3_rep.bin $O/strict/$o; mv app/data/spray_${v}_h_E5$t${k}_cf0.3.bin $O/soft/$o; rm -f $f/walk_${e}.npz $f/walk_${e}_p*.npz; echo "$(date +%T) $k $v done"; }; export -f one
printf '%s\n' "$LIST" | grep . | xargs -P${PAR:-4} -L1 bash -c 'one "$@"' _
