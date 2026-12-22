# Runs in the Colab kernel and keeps it busy (an idle kernel lost the session after 30 minutes on 2026-12-22); prints progress for 50 minutes
import time, subprocess, os
for _ in range(100):
    L = open("/content/logs/jobs.log").read().splitlines() if os.path.exists("/content/logs/jobs.log") else []
    g = subprocess.run("nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader; uptime | sed 's/.*average//'; ls /content/clew/data/oneside | grep -c npz", shell=True, capture_output=True, text=True).stdout.split("\n")
    print(time.strftime("%T"), sum(" ok " in l for l in L), "ok,", sum("FAILED" in l for l in L), "failed |", *g[:3], "|", L[-1][:200] if L else "", flush=True)
    time.sleep(30)
