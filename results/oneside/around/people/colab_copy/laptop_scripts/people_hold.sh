# my edge factor run started without the common lock: take the lock for it now and hold it until it ends; the second side is not started by the old script
date; for p in $(pgrep -f "cpu_jobs/.*people_tones2\.sh"); do echo "stopping my queue script $p, the run on the card goes on"; kill $p; done
p=$(pgrep -f "python3.*people_v4_tones.py" | head -1); echo "my run on the card: ${p:-none} $(ps -o etimes=,args= -p ${p:-0})"; nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader
exec 8>/content/gpu_test.lock; flock 8; echo "lock held $(date +%T)"; while [ -n "$p" ] && kill -0 $p 2>/dev/null; do sleep 1; done; echo "run ended, lock free $(date +%T)"; md5sum /content/clew/sim/{walk,joints,hollow_rims,rim_pairs,seams,s_fix,edge_mix,hollow,fast_sum}.py; echo END
