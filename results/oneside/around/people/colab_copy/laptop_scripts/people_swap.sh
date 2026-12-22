# stop my own step 2 (idle: it waits for memory that it holds itself) with its script and my waiting count
date +%T; for s in $(pgrep -f "cpu_jobs/.*people_step2\.sh|cpu_jobs/.*people_sill2\.sh"); do kill $s && echo "stopped my script $s"; done
for q in 107623 99533; do ps -o args= -p $q | grep -q "people_v4_paths.py" && kill $q && echo "stopped my process $q"; done; sleep 5; pgrep -af "people_" | cut -c1-120; nvidia-smi --query-gpu=memory.free --format=csv,noheader; echo END
