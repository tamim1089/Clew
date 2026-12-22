# On Colab: N workers take the first job line of /content/jobs.txt ("front G112", "west G41", "westlow G41") that has no scan yet. The file is read again before
# every job, so a new order needs only an upload. /content/ctl.sh, if uploaded, is run once (output in logs/ctl.log): works while the kernel is busy.
# A restart of this runner ends the side scans that run at that moment (12:27 on 2026-12-22, west G501): swap it only between scans. A front scan lives on, its output goes to colab_scan.py.
import subprocess, sys, os, time, threading
os.chdir("/content/clew"); os.makedirs("data/oneside", exist_ok=True)
E = dict(os.environ, HOLLOW="1", TX_PER_TRACE="1", EDGE_MIX="2", SPEC_TABLE="268435456", MAX_PATHS="8388608", PYTHONPATH="/content/clew/sim:/content/clew/sim/lab", HARD="1", FB_DB="20", ELEMENT="tr38901", DIFFRACTION="1", RAY_PASS=open("/content/ray_pass").read().strip() if os.path.exists("/content/ray_pass") else "0.8", RAYS=open("/content/rays").read().strip() if os.path.exists("/content/rays") else "600000", DEPTH="8", OMP_NUM_THREADS="2")
log = open("/content/logs/jobs.log", "a", buffering=1); lock = threading.Lock(); taken = {}
def out(l):
    if l.startswith("people "): return [f"data/oneside/around_people_{l.split()[1]}.npz"]
    s, v = l.split(); return [f"data/oneside/walk_A_bnd_h_{m}_v{v}.npz" for m in (("pole", "boom") if s == "front" else (s,))]
NEED = lambda l: 12.5 if l.startswith("front") else 5.2                 # GB on the card, largest seen on 2026-12-22 (front G502, sides of G501 and G502)
ROOM = 22.0 - 2.6                                                      # card of 22.5 GB; 2.6 GB stay for the people test. At 12:21 a front scan, two sides and people together ended a scan with an OptiX error
def todo():
    with lock:
        for l in open("/content/jobs.txt"):
            l = l.strip()
            if l and taken.get(l, 0) < 4 and l not in run and not (l.startswith("people") and sum(r.startswith("people") for r in run) >= (4 if os.cpu_count() >= 40 else 1)) and not all(os.path.exists(f) for f in out(l)):
                if run and sum(map(NEED, run)) + NEED(l) > ROOM: return None     # wait for the next in line instead of passing it, or a front scan would never start
                taken[l] = taken.get(l, 0) + 1; run.add(l); return l
run = set(); stop = [int(sys.argv[1])]
def work(k):
    while True:
        l = todo() if k < stop[0] - len(held) else None
        if l is None: time.sleep(5); continue
        s, v = l.split(); t = time.time()
        c, e = ([sys.executable, "tools/colab/colab_scan.py", v], dict(E, SIDE="front")) if s == "front" else ([sys.executable, "-W", "ignore", "sim/lab/people_around.py", "trace"], dict(E, VILLA=v, NOPEOPLE="1")) if s.startswith("people") else ([sys.executable, "-W", "ignore", "sim/lab/around_hollow.py", "trace", s], dict(E, VILLA=v, SIDE=next(q for q in ("west", "east", "back", "front") if s.startswith(q))))
        
        try: r = subprocess.run(c, env=e, capture_output=True, text=True, timeout=2400 if s.startswith("people") else 5400)
        except subprocess.TimeoutExpired: r = subprocess.CompletedProcess(c, 1, "", "hung, stopped")
        run.discard(l)
        if r.returncode: time.sleep(15)                         # usually no GPU memory: let the others finish
        log.write(f"{time.strftime('%T')} {l} {'ok' if r.returncode == 0 else 'FAILED ' + (r.stderr or '')[-300:].replace(chr(10), ' ')} {time.time() - t:.0f} s\n")
def adopt():
    """Scans still running from an earlier runner count as taken until they end."""
    for q in os.listdir("/proc"):
        try:
            c = open(f"/proc/{q}/cmdline").read().split("\0")[:-1]; v = dict(e.split("=", 1) for e in open(f"/proc/{q}/environ").read().split("\0") if "=" in e).get("VILLA")
        except OSError: continue
        front = any("colab_scan.py" in a for a in c); v = c[-1] if front else v
        if (front or any("around_hollow.py" in a or "around.py" in a or "people_around" in a for a in c)) and c[0].endswith(("python", "python3")) and v:
            l = f"front {v}" if front else f"people {v}" if any("people_around" in a for a in c) else f"{c[-1]} {v}"; run.add(l); held.append(1)
            def wait(q=q, l=l):
                while os.path.exists(f"/proc/{q}"): time.sleep(2)
                run.discard(l); held.pop()
            threading.Thread(target=wait, daemon=True).start()
held = []; adopt(); log.write(f"{time.strftime('%T')} runner started, adopted {sorted(run)}\n")
for k in range(40): threading.Thread(target=work, args=(k,), daemon=True).start()
while True:
    if os.path.exists("/content/ctl.sh"):
        os.replace("/content/ctl.sh", "/content/ctl_run.sh")            # its output goes to a file and its end is not waited for: on 2026-12-22 a program it had left behind stopped this runner
        subprocess.Popen("(date +%T; timeout 120 bash /content/ctl_run.sh) > /content/logs/ctl.log 2>&1 < /dev/null", shell=True, start_new_session=True)
    if os.path.exists("/content/workers"): stop[0] = int(open("/content/workers").read())
    time.sleep(3)
