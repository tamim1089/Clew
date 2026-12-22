date +%T; q=$(pgrep -f "^python3 .*sim/lab/people_v4_paths.py" | head -1); echo "step 2 process ${q:-none}, $(ps -o etimes= -p ${q:-0}) s, nice $(ps -o ni= -p ${q:-0})"; nproc; uptime
nvidia-smi --query-gpu=utilization.gpu,memory.free,memory.total --format=csv,noheader
c() { awk '/^read_bytes|^rchar/{print $2}' /proc/$q/io | tr '\n' ' '; }; u() { awk '{print $14+$15}' /proc/$q/stat; }
for i in 1 2 3 4; do echo "$(date +%T) cpu $(u) wait $(cat /proc/$q/wchan 2>/dev/null) threads $(ls /proc/$q/task | wc -l) sub $(pgrep -P $q -a | cut -c1-60 | tr '\n' ' ') mine $(nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader | grep "^$q," )"; sleep 3; done; ls -la /content/p4s2 | tail -3; echo END
