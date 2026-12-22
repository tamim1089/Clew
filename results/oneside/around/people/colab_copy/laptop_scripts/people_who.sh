date +%T; for q in $(pgrep -f "gpu_test.lock"); do echo "$q parent $(ps -o ppid= -p $q) $(ps -o etimes=,args= -p $q | cut -c1-330)"; pp=$(ps -o ppid= -p $q); echo "    started by: $(ps -o args= -p $pp | cut -c1-160)"; echo "    children: $(pgrep -P $q | while read c; do ps -o pid=,etimes=,args= -p $c | cut -c1-150; done)"; done
nvidia-smi --query-gpu=memory.free --format=csv,noheader; echo END
