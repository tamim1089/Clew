n=/content/clew/sim/lab/people_v4_paths.py; o=/content/p4r/frozen_step2/sim/lab/people_v4_paths.py; cp $n $o.new && mv $o.new $o; md5sum $o
for i in $(seq 100); do ls /content/p4s2/*.npz >/dev/null 2>&1 && break; pgrep -f "cpu_jobs/.*people_step2\.sh" >/dev/null || break; sleep 3; done
date +%T; ls -la /content/p4s2; for x in $(pgrep -f "people_v4|gpu_test.lock"); do echo "$x $(ps -o etimes=,args= -p $x | cut -c1-110)"; done; nvidia-smi --query-gpu=memory.free --format=csv,noheader; echo END
