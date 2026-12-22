"""Dry against damp from 20 m, G503 west and east, pole. Frozen before any damp far file exists. Simulated.
Scoring is Crane's frozen far script (crane_far_score.py, rules A and B), unchanged. Added here: the level of the true inner walls against the house face, dry and damp.
  python sim/lab/ant_damp_score.py G503      (needs results/neon/raw_hollow_G503_{west,east}_far20_pole.npz and ..._far20_pole_wet.npz)
Prediction: damp lowers inner walls against the face by 8 to 20 dB (rule B's map, median per side).
Verdict lines, rule B, west and east drawn together:
  damp walls SEEN only if shown >= 0.50, wrong <= 0.30, walls moved 1.0 m shows <= half as much, and with wall echoes cut it draws under a quarter of the metres.
  Otherwise NOT SEEN. If dry also fails these lines, the damp scan says nothing about damp and is reported as that."""
import sys, hashlib, os, numpy as np; sys.path[:0] = ["sim", "sim/lab"]
assert hashlib.sha256(open("sim/lab/crane_far_score.py", "rb").read()).hexdigest()[:16] == "2ba92d181a17e726"
import crane_far_score as S
def level(f, villa, side):
    u, dv, deep, flip, A0, Az, z0, g = S.one(f, villa, side); vals = []
    for w in S.walls_of(villa, side):
        d = deep - dv if flip else dv
        band = np.abs(d - (w["at"] + (-.15 if flip else .15))) <= .2
        for i in np.nonzero((u > w["a"]) & (u < w["b"]))[0]:
            x = Az[i][band]; x = x[x > -900]
            if len(x): vals.append(x.max())
    return float(np.median(vals)) if vals else float("nan")
if __name__ == "__main__":
    villa = sys.argv[1]
    for tag in ("pole", "pole_wet"):
        files = [f"results/neon/raw_hollow_{villa}_{s}_far20_{tag}.npz" for s in ("west", "east")]
        files = [f for f in files if os.path.exists(f)]
        if not files: print(tag, "no file"); continue
        for f in files: print(f"{tag} {f.split('_')[3]}: inner walls {level(f, villa, f.split('_')[3]):.1f} dB against the face", flush=True)
        S.run(files)
