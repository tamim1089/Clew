# upper agent: read only, where does the turned scan stand
date; ls -la /content/upper_turned /content/upper_turned/data/oneside; echo "--- trace.log"; tail -5 /content/upper_turned/trace.log; cat /content/upper_turned/data/oneside/progress_* 2>/dev/null
echo "--- card"; nvidia-smi --query-gpu=memory.free,memory.used --format=csv,noheader; echo "--- lock holders"; fuser -v /content/gpu_test.lock 2>&1; ps -eo pid,etimes,args | grep -E "around_|people_|colab_scan|gpu_test.lock|upper_turned" | grep -v grep | cut -c1-170; echo END
