# the G502 run goes on; its next floor gets the tracer with the 3.5 GB limit. A guard runs beside it by itself and puts the limit back to 4.5 GB. My waiting count gives its place in the runner back (queued again later)
exec 7>/content/p4r/g502c.lock; flock -n 7 || { echo "a second copy, stopped"; exit 0; }
date +%T; X=/content/p4r/frozen_step2b; pgrep -af "^python3 .*people_v4_paths" | cut -c1-100
cat > /content/p4r/guard.sh <<'G'
J=/content/logs/jobs.log; n0=$(grep -c FAILED $J); pk=0; echo "guard from $(date +%T), limit $(cat /content/p4r/room_mib), FAILED lines at the start $n0"
while pgrep -f "cpu_jobs/.*people_g502_people_step2b\.sh" >/dev/null; do sleep 3; q=$(pgrep -f "^python3 .*sim/lab/people_v4_paths.py" | head -1); m=$(nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader,nounits | awk -F', ' -v q="${q:-0}" '$1==q{print $2}'); [ "${m:-0}" -gt $pk ] && { pk=$m; echo "peak $pk MiB $(date +%T) pid $q"; }
if [ "$(cat /content/p4r/room_mib)" = 3584 ]; then [ $pk -gt 2600 ] && { echo 4608 > /content/p4r/room_mib; echo "GUARD $(date +%T) my process reached $pk MiB: limit back to 4.5 GB"; }; n=$(grep -c FAILED $J); [ $n -gt $n0 ] && { echo 4608 > /content/p4r/room_mib; echo "GUARD $(date +%T) new FAILED line: limit back to 4.5 GB: $(grep FAILED $J | tail -1 | cut -c1-160)"; }; fi; done; echo "run over $(date +%T), highest $pk MiB"
G
mkdir -p /content/out/results/oneside/around/people/v4/s3; echo 3584 > /content/p4r/room_mib; setsid nohup bash /content/p4r/guard.sh > /content/out/results/oneside/around/people/v4/s3/guard.txt 2>&1 7>&- &
n=/content/clew/sim/lab/people_v4_paths.py; grep -c "def need" $n; cp $n $X/sim/lab/p.new && mv $X/sim/lab/p.new $X/sim/lab/people_v4_paths.py
for s in $(pgrep -f "cpu_jobs/done/people_sill3\.sh"); do kill $s && echo "stopped my waiting count $s"; done; sleep 4; cat /content/out/results/oneside/around/people/v4/s3/guard.txt; echo END
