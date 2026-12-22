"""Otter: try to break "side average removed + both sides must agree" (G502 east/west 1 m, simulated): control walls shifted by several amounts, outline wrong by 0.5 m. Also copy level at front windows per antenna row."""
import os, sys
os.environ["PAIRS"] = "west"; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, claude_p1_score4 as S4, raven_lowrank as RL
src = open("sim/lab/claude_p1_score4.py").read(); src = src[src.index("def score(get, kind):"):src.index('if __name__ == "__main__":')]
def run(tag, kind, comb="fmin", out=0., shifts=(0., 1.0, -1.0, 2.5, -2.5)):
    s = src.replace("np.fmax(*B)", f"np.{comb}(*B)").replace("C = {m: np.zeros((len(TT), 4)) for m in (0., 2.5)}", f"C = {{m: np.zeros((len(TT), 4)) for m in {tuple(shifts)}}}")
    a = s.index("    k = np.argmin("); s = s[:a] + "    def b(m, wl):\n        h, d, w, q = C[m].T; ok = (w <= wl * np.maximum(d, 1e-9)) & (d >= 1); return h[ok].max() / tot if ok.any() else 0.\n    print(f'{TAG}: ' + '  '.join(f'walls moved {m:+}: ' + '/'.join(f'{b(m, x):.2f}' for x in (.5, .2, .1)) for m in C), flush=True)\n"
    if out: s = s.replace("for s, far in ((s1, 0), (s2, 1)):\n            x, d, M", f"Lc = Lc + {out}\n        for s, far in ((s1, 0), (s2, 1)):\n            x, d, M", 1)
    ns = dict(S4.__dict__); ns["TAG"] = tag; exec(s, ns); ns["score"](RL.get, kind)
print("shown at wrong up to 0.50/0.20/0.10")
run("average removed, both sides agree, real yard", "mean:none")
run("yard absent, either side, outline right", "off:noext", "fmax", shifts=(0.,))
run("yard absent, either side, outline 0.5 m too wide", "off:noext", "fmax", .5, shifts=(0.,))
run("yard absent, either side, outline 0.5 m too narrow", "off:noext", "fmax", -.5, shifts=(0.,))
