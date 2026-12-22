"""Ways to join east and west, and ways to ask a mark to repeat (P4.4, P4.5). G502, 1.0 m, yard removed, simulated, same villa: leads only."""
import os, sys, inspect; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_controls as C, neon_hood_reconstruct as H
u, v, WL = C.u, C.v, C.WL
base = inspect.getsource(H.focus_side_fullband); orig = H.focus_side_fullband
def raw_maps(edit=None, seed=42):
    if edit:
        ns = dict(H.__dict__); a = 'nf = len(freqs)'; assert a in base; exec(base.replace(a, edit + "\n    " + a), ns); f = ns["focus_side_fullband"]
    else: f = orig
    B = []
    for s in ("west", "east"):
        _, x, d, M, _ = f(f"results/neon/raw_hollow_G502_{s}_{os.environ['TAG']}.npz", "G502", s, seed=seed)
        A = np.array([np.interp(15. - v if s == "east" else v, d, M[np.argmin(np.abs(x - q))], left=np.nan, right=np.nan) for q in u]); B.append(A - np.nanmedian(A))
    return B
fill = lambda A: np.nan_to_num(A, nan=-999.)
def say(name, A):
    A = fill(A); print(f"{name:44s} 0.20/0.01: {C.best(A, WL)[0]:.2f}/{C.best(A, WL, .01)[0]:.2f}", flush=True)
what = sys.argv[1]
if what == "join":
    W, E_ = raw_maps(); both = np.fmax(W, E_)
    say("stronger of the two (as now)", both); say("mean of the two", np.where(np.isnan(W), E_, np.where(np.isnan(E_), W, (W + E_) / 2)))
    wt = np.clip((v - 4) / 7, 0, 1)                      # 0 near the west walk, 1 near the east walk
    say("far side turned down 10 dB beyond 7.5 m", np.fmax(W - 10 * (v > 7.5), E_ - 10 * (v < 7.5)))
    say("far side turned down 3 dB beyond 7.5 m", np.fmax(W - 3 * (v > 7.5), E_ - 3 * (v < 7.5)))
    for dx in (.1, .2, .3):
        say(f"east map shifted {dx} m in depth (outline error)", np.fmax(W, np.roll(E_, int(round(dx / .03)), 1)))
    for k in (1, 3, 5):
        say(f"east map shifted {k/10} m along the walk", np.fmax(W, np.roll(E_, k, 0)))
    say("east map flipped along the walk", np.fmax(W, E_[::-1]))
    say("east map not mirrored in depth", np.fmax(W, E_[:, ::-1]))
elif what == "rows":
    one = lambda z: f"m = np.isclose(tx[:,2], {z}, atol=.05) & np.isclose(rx[:,2], {z}, atol=.05); H, tx, rx = H[m], tx[m], rx[m]"
    a, b = (np.fmax(*raw_maps(one(z))) for z in (2.0, 2.3)); say("row 2.0 only", a); say("row 2.3 only", b); say("must show in both rows", np.minimum(a, b))
    lo, hi = (np.fmax(*raw_maps(e)) for e in ("H, freqs = H[:, :201], freqs[:201]", "H, freqs = H[:, 200:], freqs[200:]")); say("lower half band only (1.6 to 3.2 GHz)", lo); say("upper half band only (3.2 to 4.8 GHz)", hi); say("must show in both half bands", np.minimum(lo, hi))
elif what == "faces":
    W, E_ = raw_maps(); A = fill(np.fmax(W, E_))
    for gap in (.1, .15, .2):                          # second face this much deeper or shallower
        k = int(round(gap / .03)); other = np.maximum(np.roll(A, k, 1), np.roll(A, -k, 1))
        for drop in (6, 12): say(f"needs a second echo {gap} m away within {drop} dB", np.where(other > A - drop, A, -999.))
