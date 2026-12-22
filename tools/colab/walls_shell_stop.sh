# walls agent: ends ONLY my own waiting jobs errors east, back, front (checked by full name). One that is already tracing is left alone.
date; tree() { local c; for c in $(pgrep -P $1); do tree $c; done; echo $1; }
for s in east back front; do for p in $(pgrep -fx "bash /content/cpu_jobs/done/walls_shell_errors_$s.sh"); do
  all=$(tree $p); if ps -o args= -p $(echo $all | tr ' ' ',') | grep -q "bare_house.py errors"; then echo "$s: tracing, left alone"; else echo "$s: waiting, ending $all"; ps -o pid=,args= -p $(echo $all | tr ' ' ',') | cut -c1-120; kill $p; for c in $all; do [ $c = $p ] || kill $c 2>/dev/null; done; fi
done; done; sleep 3; echo "left:"; ps -eo pid,etimes,args | grep -E "walls_shell|bare_house|around_|colab_scan|gpu_test.lock" | grep -v grep | cut -c1-140
nvidia-smi --query-gpu=memory.free --format=csv,noheader; ls -la /content/clew/data/oneside/hollow_G50*; ls /content/out/results/oneside/around/profile_hollow | grep G503; echo END
