"""Tally of ant_recipes.py output, and the two-way outer-wall loss each simulated house can bear before its loud inner echoes reach the -46 dB floor. Calculated."""
import os, sys; os.environ.update(VILLA="G502", HARD="1", SIDE="west"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, hollow as H, block_shape as B
src = open("sim/lab/ant_recipes.py").read(); ns = {}; sys.argv = ["x", "dry"]; exec(src.split("pk = lambda")[0], ns)
S = "/tmp/claude-1000/s/314614984985/scratchpad"; bear = []
for h in ("G501", "G502", "G503", "G504", "G505"):
    q = np.load(f"{S}/AwAe_{h}.npz"); m = np.maximum(q["Aw"], q["Ae"]).max(1); margin = np.percentile(m[m > -900], 75) + 46
    _, To = ns["block"](H.draw("out", h, 0.)[1], 1, .2); l = -10 * np.log10(np.mean(np.abs(To) ** 4)); bear.append(l + margin); print(f"{h}: own outer block {l:.1f} dB two ways (dry), margin {margin:.1f}, can bear {l + margin:.1f} dB")
bear = np.array(bear); med = np.median(bear); print(f"bearable two-way outer loss: lowest house {bear.min():.0f}, middle {med:.0f}, highest {bear.max():.0f} dB")
for mode in ("dry", "damp"):
    R = [l.split() for l in open(f"docs/debate/agents/ant/recipes_{mode}.txt")]
    for kind in ("render", "bare"):
        a = np.array([[float(r[4]), float(r[6])] for r in R if r[1] == kind]); o, l = a[:, 0], a[:, 1]; d = (o >= -5) & (o <= 35)
        print(f"{mode:4s} {kind:6s} ({len(a)}): offset middle {np.median(o):.1f} ({o.min():.1f} to {o.max():.1f}) cm, inside -5..35: {d.sum()}/{len(a)} | loss middle {np.median(l):.1f} ({l.min():.1f} to {l.max():.1f}) dB, under the middle house's limit {(l < med).sum()}/{len(a)}, under the weakest house's {(l < bear.min()).sum()}/{len(a)} | both, middle house: {(d & (l < med)).sum()}/{len(a)}")
real = dict([("Stone dry block 194 mm (10.9-14.9 one way)", (22, 30)), ("Zhekov cavity block 212 mm, band mean", (25, 26)), ("Zhekov cavity block, worst tones", (48, 56)), ("Wilson cinder block dry (6.7-10.3)", (13, 21)), ("Wilson cinder block wet (7.4-12.4)", (15, 25)), ("NIST solid concrete 203 mm (40-53)", (80, 106)), ("ITU dry concrete 200 mm (18)", (36, 36))])
for n, (lo, hi) in real.items(): print(f"measured {n:48s} two ways {lo} to {hi} dB: {'passes' if hi <= bear.min() else 'fails' if lo > med else 'depends on the house'}")
