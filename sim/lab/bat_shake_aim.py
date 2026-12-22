"""Bat: sway and phase faults (bat_shake_far.fault, unchanged) on one aimed far scan, rule C at all depths. Simulated. Usage: python bat_shake_aim.py <far20 npz> <kind> <level> [<level> ...]"""
import os, sys, io, contextlib, inspect, numpy as np; sys.path[:0] = ["sim", "sim/lab"]
import bat_shake_far as B
R, SP = B.R, "/dev/shm/bat_shake"                    # in memory: the disk is at its limit
os.makedirs(SP, exist_ok=True); S = R.S; src = inspect.getsource(S.one); assert src.count("/tmp/claude-1000/s/314614984985/scratchpad/late_") == 1
exec(src.replace("/tmp/claude-1000/s/314614984985/scratchpad/late_", SP + "/late_"), S.__dict__)          # only where the temp file goes changes
def one(f, kind, a, seed):
    p = f"{SP}/shake_aim/bat{os.getpid()}_{os.path.basename(f)}"; os.makedirs(os.path.dirname(p), exist_ok=True); d = dict(np.load(f))
    np.savez(p, **(B.fault(d, kind, a, np.random.default_rng([seed, 0])) if a else d)); del d
    try:
        with contextlib.redirect_stdout(io.StringIO()): q = R.load(p); M = R.lines(q, "C")
    finally:
        os.remove(p); late = f"{SP}/late_{os.path.basename(p)}"
        if os.path.exists(late): os.remove(late)
    s, w, t, dr = R.score(q, M); return s, w * dr, dr, t
f, kind = sys.argv[1], sys.argv[2]
for a in map(float, sys.argv[3:]):
    for seed in ((1, 2, 3) if a else (1,)):
        s, fm, dr, t = one(f, kind, a, seed); print(f"{os.path.basename(f)} {kind} {a:g} seed {seed} | shown {s:.3f} of {t:.1f} m | false {fm:.1f} m of {dr:.1f} m drawn", flush=True)
