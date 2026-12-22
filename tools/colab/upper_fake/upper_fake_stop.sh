# upper agent: handover. End only my own waiting or running jobs (own script names upper_*, and their own children). Then list what of mine exists on Colab.
date; O=/content/out/results/oneside/around/fake; tail -2 /content/upper_fake/*.log 2>/dev/null
for p in $(pgrep -f "^bash /content/cpu_jobs/.*upper_[a-z0-9_]*.sh$"); do n=$(tr '\0' ' ' < /proc/$p/cmdline); case "$n" in *upper_fake_stop.sh*) continue;; esac
  c=$(pgrep -P $p); echo "ending my job $p: $n children: $c"; kill $p; for k in $c; do g=$(pgrep -P $k); echo "   child $k $(tr '\0' ' ' < /proc/$k/cmdline | cut -c1-160) grandchild $g"; kill $k $g 2>/dev/null; done; done; sleep 4
echo "still mine:"; pgrep -af "fake_paths.py|fake_spots|upper_fake_trace|upper_turned|up[0-9]" | grep -v stop || echo none
ls -la $O $O/paths3 $O/paths2_ | tail -60; echo "== my folders"; du -sh /content/upper_* 2>/dev/null; for d in /content/upper_*; do echo "-- $d"; find $d -type f -not -path "*/sim/*" -not -path "*/meshes/*" -size +0 -printf "%s %p\n" | head -40; done
echo "== scripts of mine that differ from the common copy"; for d in /content/upper_*; do [ -d $d/sim ] && diff -rq $d/sim /content/clew/sim | grep -v pycache | head -10; done; echo "== shell"; ls -la /content/walls_shell/data/oneside/*.npz; echo END
