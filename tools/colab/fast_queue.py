"""Runs on the Colab machine and keeps the card full: takes jobs from /content/q.txt ("G502 front", "G502 front noin", "G502 front no_furn"; lines may be added while it runs), cuts each into pieces of 8 windows and
always has N processes going, also across jobs. A finished job: results/neon/raw_hollow_..._back10[_v_name].npz and a line in /content/qdone.txt.   python3 -u tools/colab/fast_queue.py 6"""
import subprocess as s, sys, os, time, glob, re
N = int(sys.argv[1]); PIECE = 8; NWIN = 40; run, left, bad = {}, {}, {}; base = dict(os.environ, AIM="0.9", EVEN="0.8,0.5", UNION="2", SEED="42", ROWS="2.3,2.8", NEON_RAYS="8000000", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MPLCONFIGDIR="/tmp")
MORE = dict(lf=dict(BAND="0.5,1.5"), low=dict(ROWS="1.2,1.5"), drone=dict(ROWS="4.5,6.0"), seed43=dict(SEED="43"), rays16m=dict(NEON_RAYS="16000000", PATH_ROOM="3000000"))      # low and drone: other antenna heights, seed43 and rays16m: how much the simulator itself wobbles
# over, over2: antennas 0.5 and 1.0 m, or 1.0 and 1.5 m, above the top of the garden wall, which anyone can see from the street
# z43_48: antennas at 4.3 and 4.8 m over the ground, any two heights that way
Z = lambda w: re.fullmatch(r"z(\d\d)_(\d\d)", w)
WALL = {}
def rows(v, up):
    if v not in WALL: WALL[v] = float(s.run([sys.executable, "-c", "import sys; sys.path[:0] = ['sim', 'sim/lab']; import villa as V; print('H', V.HARD_INFO['garden_wall_m'])"], env=dict(os.environ, VILLA=v, HARD="1"), capture_output=True, text=True, check=True).stdout.split("H ")[-1].split()[0])
    return dict(ROWS=",".join(f"{WALL[v] + u:.2f}" for u in up))
OVER = dict(over=(.5, 1.0), over2=(1.0, 1.5)); os.makedirs("log", exist_ok=True); clock = lambda: time.strftime("%H:%M:%S", time.gmtime(time.time() + 4 * 3600))
def say(x): print(clock(), x, flush=True)
def parts(job):
    v, side, *n = job.split(); e = dict(base); tag = "".join("_noin" if w == "noin" else "_" + w if w in MORE or w in OVER or Z(w) else "_v_" + w for w in n)      # words after the side: noin, one of MORE, or the name of a file in sim/lab/variants
    for w in n: e.update(dict(NOINNER="1") if w == "noin" else MORE[w] if w in MORE else dict(ROWS=",".join(f"{int(x) / 10:.1f}" for x in Z(w).groups())) if Z(w) else rows(v, OVER[w]) if w in OVER else dict(VARIANT=w))
    return [sys.executable, "-u", "sim/lab/claude_far_windows.py", v, side], dict(e, VTAG=tag), f"{v}_{side}", tag
out = lambda job: "results/neon/raw_hollow_{2}_far20_pole_back10{3}.npz".format(*parts(job))
def start(job, k):
    go, e, a, tag = parts(job); w = [str(i) for i in range(k, NWIN + (5 if k + PIECE >= NWIN else 0)) if i < k + PIECE or k + PIECE >= NWIN]
    run[s.Popen(["nice", "-n", "12"] + go + w, env=e, stdout=open(f"log/{a}{tag}_{k}.txt", "w"), stderr=s.STDOUT)] = (job, k); left[job][1] += 1
while True:
    for p in [p for p in run if p.poll() is not None]:
        job, k = run.pop(p); left[job][1] -= 1
        if p.returncode: bad[job] = bad.get(job, 0) + 1; go, e, a, tag = parts(job); say(f"PIECE FAILED {job} {k}: " + (open(f"log/{a}{tag}_{k}.txt").read().strip().splitlines() or ["?"])[-1][:160]); left[job][0] = left[job][0] if bad[job] > 1 else left[job][0] + [k]      # one more try, then the job is given up
        if not left[job][0] and not left[job][1]:
            go, e, a, tag = parts(job); t = time.time() - left[job][2]; q = s.run(go, env=e, capture_output=True, text=True) if bad.get(job, 0) < 2 else None; ok = os.path.exists(out(job))
            open("/content/qdone.txt", "a").write(f"{job} | {'ok' if ok else 'FAILED'}\n"); say(f"{'home' if ok else 'FAILED'}: {job}, {t:.0f} s"); left.pop(job)
    done = {l.split(" |")[0] for l in open("/content/qdone.txt")} if os.path.exists("/content/qdone.txt") else set()
    alone = False
    for job in [" ".join(l.split()) for l in open("/content/q.txt") if l.strip() and l[0] != "#"]:
        if job in done or job in left: continue
        if job[0] == "!":                                              # a line "! command": needs the whole card, so everything running ends first and nothing new starts
            if not run and not left:
                say("alone: " + job); t = time.time(); rc = s.call(job[1:], shell=True, stdout=open("log/alone.txt", "a"), stderr=s.STDOUT); open("/content/qdone.txt", "a").write(f"{job} | {'ok' if not rc else 'FAILED'}\n"); say(f"{'home' if not rc else 'FAILED'}: {job}, {time.time() - t:.0f} s")
            alone = True; break
        if os.path.exists(out(job)): open("/content/qdone.txt", "a").write(f"{job} | ok\n"); done.add(job); continue
        if len(run) + sum(len(v[0]) for v in left.values()) < N + 2: left[job] = [list(range(0, NWIN, PIECE)), 0, time.time()]; say("start: " + job)
    for job in list(left):
        while left[job][0] and len(run) < N: start(job, left[job][0].pop(0))
    time.sleep(1)
