"""Wolf: three test rows answered from stored files for the 20 m stand. CALCULATED, nothing traced or measured. Kill numbers are in wolf/check.md."""
import io, contextlib, numpy as np
src = open("sim/lab/wolf_far.py").read()
with contextlib.redirect_stdout(io.StringIO()): exec(src)          # same spots, walls and saved echoes as the frozen far table
rng = np.random.default_rng(11)
print("P6.5.1 / P6.5.2, 25 mW (garden wall not counted: best case)")
for post in ("sitting", "lying"):
    a, b = found(post, "one unit", 2, 46), found(post, "two, opposite sides", 8, 46)
    gain = np.median(10 * np.log10(F[:, [0, 1]].sum(1) * 8 / (F[:, 0] * 2)))
    same = found(post, "one unit", 16, 46)                          # control: same energy, same side
    print(f"  {post:8s} one unit 2 min {a:.2f} | two opposite 8 min {b:.2f} | median gain {gain:.1f} dB | control one side 16 min {same:.2f}")
# P6.8.2: can echo strength alone tell an adult from a cat?  -11 dBsm with 3 dB spread, facing unknown, cat 12 dB weaker
os.environ.update(HARD="1")
def draw(known):
    out = []
    for g in range(len(G)):
        for _ in range(40):
            facing = rng.uniform(0, 2 * np.pi, 2)
            br2 = np.mean((.2 + .8 * np.maximum(np.cos(facing), 0)) ** 2)     # two sides, plan and place known
            out.append(10 * np.log10(br2 if known else F[g, [0, 1]].mean()) + rng.normal(0, 3))
    return np.array(out)
for known, name in ((False, "place and walls unknown"), (True, "distance and walls corrected")):
    p, c = draw(known), draw(known) - 12
    line = np.quantile(p, .10)
    sh = rng.permutation(np.r_[p, c]); ctrl = (sh[:len(c)] >= np.quantile(sh[len(c):], .10)).mean()
    need = next(o for o in range(0, 61) if (p - o >= line).mean() <= .10)
    print(f"P6.8.2 {name:30s}| line keeps 0.90 of people, passes {(c >= line).mean():.2f} of cats | shuffled control {ctrl:.2f} | cat must be {need} dB weaker for 0.10")
