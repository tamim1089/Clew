# my step 2 process holds 3.3 GB: is it idle? Only then stop it, with its own script and my waiting count (own processes only)
date +%T; q=$(pgrep -f "^python3 .*sim/lab/people_v4_paths.py" | head -1); [ -z "$q" ] && { echo "step 2 is not running"; echo END; exit 0; }
u() { awk '{print $14+$15}' /proc/$q/stat; }; a=$(u); n=$(ls /content/p4s2 | wc -l); sleep 20; b=$(u); echo "cpu used in 20 s: $((b - a)) hundredths; children: $(pgrep -P $q | wc -l); files $n"
if [ $((b - a)) -lt 100 ]; then for s in $(pgrep -f "cpu_jobs/.*people_step2\.sh|cpu_jobs/.*people_sill2\.sh"); do kill $s && echo "stopped my script $s"; done; f=$(ps -o ppid= -p $q); kill $q && echo "stopped my process $q"; else echo "it is working: left alone"; fi
sleep 4; nvidia-smi --query-gpu=memory.free --format=csv,noheader; for x in $(pgrep -f "people_v4|gpu_test.lock"); do echo "$x $(ps -o etimes=,args= -p $x | cut -c1-110)"; done; echo END
