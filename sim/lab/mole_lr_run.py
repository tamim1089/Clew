"""Mole: runs the frozen mole_lr_doors.py unchanged, keeping each solved wall on disk so that the 90 s limit of slot.sh can be resumed. Rerun until it prints the result."""
import os, sys, pickle, hashlib, runpy, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
assert hashlib.sha256(open(os.path.join(HERE, "mole_lr_doors.py"), "rb").read()).hexdigest()[:16] == "91a3844bcbde9beb"
C = "/tmp/claude-1000/s/314614984985/scratchpad/lrcache"; os.makedirs(C, exist_ok=True)
v = sys.argv[2]; axis = next((x.split("=")[1] for x in sys.argv if x.startswith("--axis=")), "x")
os.environ.update(VILLA=v, HARD="1", JOINT="1")
import doors6_wall as D
orig = D.solved_joint


def cached(sc, side, d, a, b, front, lo, hi):
    p = f"{C}/{v}_{axis}_{side}_{d:.2f}_{a:.2f}_{b:.2f}.pkl"
    if os.path.exists(p):
        return pickle.load(open(p, "rb"))
    t = time.time(); r = orig(sc, side, d, a, b, front, lo, hi)
    pickle.dump(r, open(p + ".tmp", "wb")); os.replace(p + ".tmp", p)
    print(f"solved {side} d={d:.1f} {a:.1f}-{b:.1f} rows {sorted(r[1])} in {time.time() - t:.0f} s", flush=True)
    return r


D.solved_joint = cached
runpy.run_path(os.path.join(HERE, "mole_lr_doors.py"), run_name="__main__")
