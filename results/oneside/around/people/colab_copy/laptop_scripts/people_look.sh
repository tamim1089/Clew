date +%T; nvidia-smi --query-gpu=memory.free --format=csv,noheader; nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader
for p in $(pgrep -f "people_v4|flock /content/gpu_test.lock"); do echo "$p $(ps -o etimes=,args= -p $p | cut -c1-110)"; done
ls -la /content/p4s2 2>/dev/null | tail -5; ls -la /content/p4r/tones | tail -5; echo END
