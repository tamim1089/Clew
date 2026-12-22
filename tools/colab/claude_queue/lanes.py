"""Runs on the Colab machine. Two lanes side by side; each takes the next line of its file that isn't done yet, so lines can be added while it runs.
Line: name | minutes allowed | folder | shell command. Log per job in /content/claude/log/<name>.txt, one line per event in /content/claude/events.txt. A failed job does not stop the lane."""
import subprocess as s, sys, time, os, signal
R = "/content/claude"; os.makedirs(R + "/log", exist_ok=True); lane = sys.argv[1]; tried = set(); idle = 0
def say(x):
    with open(R + "/events.txt", "a") as f: f.write(time.strftime("%H:%M:%S ", time.gmtime(time.time() + 4 * 3600)) + lane + " " + x + "\n")
say("lane starts")
while idle < 480:
    done = {l.split()[0] for l in open(R + "/done.txt")} if os.path.exists(R + "/done.txt") else set()
    job = next((q for q in ([p.strip() for p in l.split("|", 3)] for l in open(f"{R}/{lane}.txt") if l.count("|") >= 3 and l[0] != "#") if q[0] not in done | tried), None)
    if not job: idle += 1; time.sleep(15); continue
    idle = 0; name, mins, folder, cmd = job; tried.add(name); t = time.time(); say(f"start {name}")
    with open(f"{R}/log/{name}.txt", "w") as f:
        p = s.Popen(cmd, shell=True, cwd=folder, stdout=f, stderr=s.STDOUT, start_new_session=True, executable="/bin/bash")
        try: rc = p.wait(float(mins) * 60)
        except s.TimeoutExpired: os.killpg(p.pid, signal.SIGKILL); rc = "timeout"
    if rc == 0: open(R + "/done.txt", "a").write(name + "\n")
    say(f"end {name} rc={rc} {time.time() - t:.0f}s")
say("lane empty, stops")
