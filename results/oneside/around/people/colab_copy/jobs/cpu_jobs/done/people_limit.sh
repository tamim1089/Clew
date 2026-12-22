date +%T; n=/content/clew/sim/lab/people_v4_paths.py; o=/content/p4r/frozen_step2/sim/lab/people_v4_paths.py
grep -c 4608 $n; if pgrep -f "^python3 .*people_v4_paths.py" >/dev/null; then echo "step 2 already runs, with the old limit"; else echo "step 2 not loaded yet"; fi
cp $n $o.new && mv $o.new $o; md5sum $n $o; nvidia-smi --query-gpu=memory.free --format=csv,noheader; for q in $(pgrep -f "people_v4|corner_rays"); do echo "$q $(ps -o etimes=,args= -p $q | cut -c1-100)"; done; echo END
