import subprocess as s, os, signal, time
def mine():      # my own scan processes on this machine, by what they run
    P = []
    for p in os.listdir("/proc"):
        if p.isdigit():
            try: c = open(f"/proc/{p}/cmdline").read().replace("\0", " ")
            except Exception: continue
            if "sim/lab/claude_far_windows.py" in c or "tools/colab/fast_scan.py" in c or "tools/colab/fast_queue.py" in c: P.append((int(p), c))
    return P
for p, c in sorted(mine(), key=lambda a: "fast_" not in a[1]):
    try: os.kill(p, signal.SIGTERM)
    except ProcessLookupError: pass
time.sleep(2); print("still there:", mine())
s.run("cd /content/clew && tar xzf /content/fast2.tgz && rm -f results/neon/windows/G504_front/*_part.npz && cp /content/queue.txt /content/q.txt", shell=True, check=True)
s.Popen("cd /content/clew && exec setsid nohup python3 -u tools/colab/fast_queue.py 8 > /content/q2.txt 2>&1 < /dev/null", shell=True); time.sleep(4)
print(s.run("cat /content/q2.txt; ls /content/clew/results/neon/windows; date", shell=True, capture_output=True, text=True).stdout)
