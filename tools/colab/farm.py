# On Colab: uses the free processor cores. Usage: farm.py <workers>. Simulated data only.
# 1. Every finished scan gets its strict and soft map (sim/lab/audit4_map2.py). 2. Any /content/cpu_jobs/<agent>_<name>.sh is run once in /content/clew, the agent with the fewest running jobs first, then the oldest job. Its log comes home while it runs.
# What must go home is put under /content/out/data/... or /content/out/results/... ; every 40 s the new files there become /content/bundles/b<number>.tgz.
import os, re, subprocess, sys, tarfile, threading, time
os.chdir("/content/clew"); N = int(sys.argv[1]); D = "data/oneside"; lock = threading.Lock(); run = set(); bad = {}; busy = {}; LOGS = "/content/out/results/cpu_logs"
for d in ("/content/cpu_jobs/done", "/content/logs/cpu", LOGS, "/content/bundles", "app/data", "results/oneside"): os.makedirs(d, exist_ok=True)
E = dict(os.environ, PYTHONPATH="/content/clew/sim:/content/clew/sim/lab", HARD="1", FB_DB="20", ELEMENT="tr38901", DIFFRACTION="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", POS_SIG="0", CF_LABEL="0.3")
log = open("/content/logs/farm.log", "a", buffering=1); PAT = re.compile(r"walk_A_bnd_h_((?:west|east|back|front)(?:low|upfoot|up|foot|real)?|pole|boom)_v(G\d+)\.npz$")
never = lambda v: 401 <= int(v[1:]) <= 440 or int(v[1:]) >= 501                     # villas that never had a scan with the old edge formula; rescans of older villas go to data/fix/...
home = lambda m, soft, v: ("data/err/soft0" if soft and m[-4:] != "real" else "data/err/real_soft" if soft else "data/colab" if m in ("pole", "boom") else "data/colab_sides").replace("data/", "data/" if never(v) else "data/fix/", 1)


def mapjob(f, m, v):
    p = f"{D}/{f}"; c = f[5:-4]; t = time.time(); r = subprocess.run([sys.executable, "-W", "ignore", "sim/lab/split_rows.py", p], env=E, capture_output=True, text=True)
    P = sorted(q[5:-4] for q in os.listdir(D) if q.startswith(f"walk_{c}_p")); C = [q for q in P if q.endswith("_p2.6")] if m == "pole" else P
    if r.returncode == 0: r = subprocess.run([sys.executable, "-W", "ignore", "sim/lab/audit4_map2.py"], env=dict(E, VILLA=v, SIDE=next(q for q in ("west", "east", "back", "front", "front") if m.startswith(q) or (q == "front" and m in ("pole", "boom"))), CASES=",".join(C), OUTTAG=f"_h_F{m}", WALK_Y="-3.0" if m == "pole" else "-1.8"), capture_output=True, text=True, timeout=1500)
    if r.returncode == 0:
        for soft, end in ((0, "_rep.bin"), (1, ".bin")):
            o = f"/content/out/{home(m, soft, v)}"; os.makedirs(o, exist_ok=True); os.replace(f"app/data/spray_{v}_h_F{m}_cf0.3{end}", f"{o}/spray_{v}_h_{m}_cf0.3_rep.bin")
        if never(v):                                                                       # small copy of the raw scan in four parts of the band, for rules that need more than marks
            s = subprocess.run([sys.executable, "-W", "ignore", "sim/lab/scan_small.py", m], env=dict(E, VILLA=v), capture_output=True, text=True); o = "/content/out/results/oneside/around/profile"; os.makedirs(o, exist_ok=True)
            if s.returncode == 0: os.replace(f"results/oneside/around/profile/{v}_{m}.npz", f"{o}/{v}_{m}.npz")
            else: log.write(f"{time.strftime('%T')} small copy {m} {v} FAILED {s.stderr[-200:]!r}\n")
    else: bad[f] = bad.get(f, 0) + 1
    for q in P: os.remove(f"{D}/walk_{q}.npz")
    log.write(f"{time.strftime('%T')} map {m} {v} {'ok' if r.returncode == 0 else 'FAILED ' + r.stderr[-250:].replace(chr(10), ' ')} {time.time() - t:.0f} s\n")


def cpujob(n):
    t = time.time(); L = f"/content/logs/cpu/{n[:-3]}.log"
    with open(L, "w") as g:
        if os.path.exists(f"{LOGS}/{n[:-3]}.log"): os.remove(f"{LOGS}/{n[:-3]}.log")
        os.link(L, f"{LOGS}/{n[:-3]}.log")
        try: rc = subprocess.run(["bash", f"/content/cpu_jobs/done/{n}"], env=E, stdout=g, stderr=subprocess.STDOUT, timeout=5400).returncode
        except subprocess.TimeoutExpired: rc = "stopped after 90 min"
    with lock: busy[n.split("_")[0]] -= 1
    log.write(f"{time.strftime('%T')} job {n} rc {rc} {time.time() - t:.0f} s\n")


def pick(k):
    with lock:
        J = sorted((n for n in os.listdir("/content/cpu_jobs") if n.endswith(".sh")), key=lambda n: (busy.get(n.split("_")[0], 0), os.path.getmtime(f"/content/cpu_jobs/{n}"))); S = sorted((f for f in os.listdir(D) if PAT.match(f) and f not in run and bad.get(f, 0) < 2), key=lambda f: -os.path.getmtime(f"{D}/{f}")); M = []
        for f in S:
            m, v = PAT.match(f).groups()
            if not os.path.exists(f"/content/out/{home(m, 1, v)}/spray_{v}_h_{m}_cf0.3_rep.bin") and time.time() - os.path.getmtime(f"{D}/{f}") > 8: M.append((f, m, v)); break
        if J and k % 4 and (k % 3 or not M):                                                # workers 0, 4, 8 only make maps: on 2026-12-22 seven waiting jobs held up two finished scans
            n = J[0]; g = n.split("_")[0]; busy[g] = busy.get(g, 0) + 1; os.replace(f"/content/cpu_jobs/{n}", f"/content/cpu_jobs/done/{n}"); run.add(n); return cpujob, n, (n,)
        if M: run.add(M[0][0]); return mapjob, M[0][0], M[0]
    return None


def work(k):
    while True:
        q = pick(k)
        if not q: time.sleep(3); continue
        try: q[0](*q[2])
        except Exception as x: bad[q[1]] = bad.get(q[1], 0) + 1; log.write(f"{time.strftime('%T')} {q[1]} FAILED {x!r}\n")
        with lock: run.discard(q[1])


for f in os.listdir("/content/logs/cpu"):                                                 # logs of jobs that an earlier farm started
    if not os.path.exists(f"{LOGS}/{f}"): os.link(f"/content/logs/cpu/{f}", f"{LOGS}/{f}")
os.nice(15)                                                                                # scans go first
for k in range(N): threading.Thread(target=work, args=(k,), daemon=True).start()
n = (int(sys.argv[2]) if len(sys.argv) > 2 else 0) + len(os.listdir("/content/bundles")); last = 0.; log.write(f"{time.strftime('%T')} farm started, {N} workers\n"); sent = {}
done_at = max((os.path.getmtime(f"/content/bundles/{f}") for f in os.listdir("/content/bundles")), default=0) - 60   # after a restart: what an earlier farm has packed is not packed again
for r, _, F in os.walk("/content/out"): sent.update({f"{r}/{f}": os.stat(f"{r}/{f}").st_mtime for f in F if os.stat(f"{r}/{f}").st_mtime < done_at})
while True:
    time.sleep(40); new = []
    for r, _, F in os.walk("/content/out"):
        for f in F:
            p = f"{r}/{f}"; s = os.stat(p)
            if sent.get(p) != s.st_mtime and (time.time() - s.st_mtime > 3 or LOGS in p): new.append(p); sent[p] = s.st_mtime
    if new:
        n += 1; t = f"/content/bundles/part_{n}"
        with tarfile.open(t, "w:gz") as z: [z.add(p, os.path.relpath(p, "/content/out")) for p in new]
        os.replace(t, f"/content/bundles/b{n:05d}.tgz"); log.write(f"{time.strftime('%T')} bundle {n}: {len(new)} files\n")
