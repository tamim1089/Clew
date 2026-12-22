#!/bin/bash
# The frozen wall rule with the radar's own echo in the profiles, row 2 and row 3 (own_body_rows.py), G502 to G505. Two versions each: as scanned and cleaned, no band inputs. Runs once. Usage: score_own.sh <villas whose profiles must still be made>
cd /home/hex/Clew; export OMP_NUM_THREADS=1 PYTHONPATH=sim:sim/lab; P="taskset -c 0-2 nice -n 10 .venv/bin/python -W ignore"; O=results/oneside/around; A="G502 G503 G504 G505"
room() { [ "$(df --output=avail -m /home | tail -1)" -gt 3500 ] || { echo "disk under 3.5 GB, stopped"; exit 1; }; }
[ -e $O/v8/score_own3.txt ] && { echo "result exists, not run again"; exit 1; }
sha256sum sim/lab/lines4_echo.py sim/lab/lines4_plan.py sim/lab/up_subtract.py | cut -c1-16 | cmp - $O/v8/frozen.txt || exit 1
md5sum sim/lab/own_body_rows.py | grep -q ^b015f72f || { echo "own_body_rows.py changed"; exit 1; }
md5sum sim/lab/own_body_tilt.py | grep -q ^02af95ef || { echo "own_body_tilt.py changed"; exit 1; }
room; for v in "$@"; do VILLA=$v HARD=1 $P sim/lab/own_body_rows.py west east back boom || exit 1; done
for r in 2 3; do
  for v in $A; do for m in west east back boom; do [ -s $O/profile_own$r/${v}_$m.npz ] || { echo "missing row $r ${v}_$m"; exit 1; }; done; done
  L=$O/v8/score_own$r.txt; D=data/err/v8_own$r; mkdir -p $D; date > $L
  for c in 0 1; do room; CLEAN=$c $P sim/lab/lines4_echo.py features $O/profile_own$r $D/clean$c $A >> $L 2>&1 || { tail -3 $L; exit 1; }; echo "=== row $r, clean $c, band 0" >> $L; WITH_BAND=0 $P sim/lab/lines4_echo.py score $D/clean$c $D/score_clean${c}_band0.json $A >> $L 2>&1 || { tail -3 $L; exit 1; }; done
  echo "=== row $r"; grep "===\|LEFT OUT pass 2, aim 0.05\|MIXED" $L | cut -c1-130
done; date; df -h /home | tail -1
