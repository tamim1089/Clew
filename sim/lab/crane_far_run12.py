"""Second reading of the far scans, declared 2026-12-23 before G504 and G505 were read: the frozen rule crane_far_v4.py, except that a line must run 1.2 m (12 lanes) instead of 0.8 m. Simulated.
The pass mark stays on the frozen rule. G501 was already read, so this reading does not count for it. Tried on G502 only. Line files get _run12 in the name, so the frozen rule's files are untouched.
  python sim/lab/crane_far_run12.py <far20 file> [<other faces> ...]"""
import sys, inspect, hashlib; sys.path[:0] = ["sim", "sim/lab"]
import crane_controls as C, crane_far_v4 as F
V = F.V
assert hashlib.sha256(open("sim/lab/crane_far_v4.py", "rb").read()).hexdigest()[:8] == "f8cbd74f"
def change(fn, module, a, b):
    s = inspect.getsource(fn); assert s.count(a) == 1, a; exec(s.replace(a, b), module.__dict__)
change(C.on_at, C, ">= 8", ">= 12")
change(V.main, V, '_{q[\'kind\']}.json', '_{q[\'kind\']}_run12.json')

if __name__ == "__main__":
    print("SECOND READING: lines under 1.2 m dropped (the frozen rule keeps 0.8 m)")
    V.main(sys.argv[1:])
    for w, d, n in F.BOTH:
        print(f"wrong, Raven's case counted as wrong (v3's way): {w / d if d else 0:.2f} of {d * .1:.1f} m | not judged: {(w - n) / (d - n) if d - n else 0:.2f} of {(d - n) * .1:.1f} m")
