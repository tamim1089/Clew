# Stops only the walls agent's own seed job (walls_seed43.sh) and the processes it started. Everything else on the machine is left alone.
tree() { for c in $(pgrep -P $1); do echo $c; tree $c; done; }
R=$(pgrep -f "^bash /content/cpu_jobs/done/walls_seed43.sh$"); [ -n "$R" ] || { echo "seed job not running"; ls -la --time-style=full-iso /content/captest/seed43_trace.log /content/captest/data/oneside/walk_A_bnd_h_back_vG503.npz /content/out/results/oneside/around/profile_seed43 2>&1; exit 0; }
L="$R"; for r in $R; do L="$L $(tree $r)"; done
for p in $L; do echo "pid $p: $(tr '\0' ' ' < /proc/$p/cmdline | cut -c1-140)"; done
kill $L; sleep 5; for p in $L; do [ -d /proc/$p ] && echo "$p still there: $(cut -d' ' -f3 /proc/$p/stat)"; done; echo "seed job left: $(pgrep -f '^bash /content/cpu_jobs/done/walls_seed43.sh$' | wc -l)"
flock -n /content/gpu_test.lock echo "test lock is free" || echo "test lock is held by someone else"; tail -3 /content/captest/seed43_trace.log 2>/dev/null; date
echo "--- is captest a link into the farm's folder?"; ls -ld /content/captest/data /content/captest/data/oneside; readlink -f /content/captest/data/oneside; ls -la --time-style=full-iso /content/captest/data/oneside | cut -c1-140; stat -c "%i %y %s %n" /content/clew/data/oneside/walk_A_bnd_h_back_vG503.npz /content/captest/data/oneside/walk_A_bnd_h_back_vG503.npz; nvidia-smi --query-gpu=memory.free,memory.total --format=csv,noheader; echo END
