cd /home/hex/Clew; P=results/oneside/around/profile; O=results/oneside/around/things5; F=$O/frozen_solver; declare -A HAD; declare -A BAD
names() { for s in west east back front; do for k in "" foot low; do echo $s$k; done; done; }
for t in $(seq 900); do
 for v in G503 G502 G501 G504 G505; do
  [ -n "${HAD[$v]}" ] && continue
  n=0; L=""; for m in $(names); do f=$P/${v}_$m.npz; [ -f $f ] && n=$((n+1)) && L="$L $f"; done; [ $n = 12 ] || continue
  K=$(stat -c "%n %s %Y" $L | md5sum); [ "$K" = "${BAD[$v]}" ] && continue; sleep 5
  if OMP_NUM_THREADS=1 taskset -c 0-2 nice -n 10 python3 -W ignore sim/lab/scan_check.py --one $v $L > /tmp/claude-1000/s/314614984985/scratchpad/check_$v.txt 2>&1; then echo "$v scan check passed"; else echo "$v REFUSED by scan check"; cut -c1-250 /tmp/claude-1000/s/314614984985/scratchpad/check_$v.txt; BAD[$v]=$K; continue; fi
  cmp -s $F/doors6_solve.py sim/lab/doors6_solve.py && cmp -s $F/doors6_wall.py sim/lab/doors6_wall.py && cmp -s $F/doors9_front.py sim/lab/doors9_front.py || { echo "FROZEN FILES CHANGED, stopped"; exit 1; }
  sed "s/VVV/$v/g" /tmp/claude-1000/s/314614984985/scratchpad/doors_frozen_job.txt > /tmp/claude-1000/s/314614984985/scratchpad/doors_f$v.sh; rm -f results/cpu_logs/doors_f$v.log
  timeout 200 tools/colab/job.sh /tmp/claude-1000/s/314614984985/scratchpad/doors_f$v.sh sim/lab/doors6_solve.py sim/lab/doors6_wall.py sim/lab/doors9_front.py >/dev/null 2>&1
  for i in $(seq 400); do sleep 20; grep -q ^END results/cpu_logs/doors_f$v.log 2>/dev/null && break; done; cut -c1-1300 results/cpu_logs/doors_f$v.log
  if grep -q "RAW FILES REFUSED" results/cpu_logs/doors_f$v.log; then BAD[$v]=$K; else HAD[$v]=1; fi
 done
 [ ${#HAD[@]} = 5 ] && break; sleep 60
done
sleep 60; ls $O/solve_G50[2-5]_true_frozen.json; [ $(ls $O/solve_G50[2-5]_true_frozen.json 2>/dev/null | wc -l) = 4 ] && python3 sim/lab/doors6_pool.py $O/solve_G50[2-5]_true_frozen.json || echo "NOT all four villas scored, no pooled number"; echo "== SECOND VERSION pooled"; [ $(ls $O/solve_G50[2-5]_front_frozen.json 2>/dev/null | wc -l) = 4 ] && python3 sim/lab/doors6_pool.py $O/solve_G50[2-5]_front_frozen.json; echo "villas handled: ${!HAD[@]}"; date
