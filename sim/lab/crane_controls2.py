"""Empty radar, threshold set on one half and used on the other, and the picture beside the truth. G502, 1.0 m, yard removed, simulated.
Run: ... crane_controls2.py <scratch folder for the two empty scans>"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_controls as C, neon_hood_reconstruct as H, inspect
u, v, WL = C.u, C.v, C.WL; A = C.marks_A(); W, at, has, hd = C.truth(WL)
T20 = C.best(A, WL)[1]
def part(on, m):
    o = on.copy(); o[~m] = False; h, d, w, _ = C.count(o, WL); tot = (has & m[None]).sum() * .1; return h / tot, w / max(d, 1e-9)
for name, m in (("first half of the walk", u < np.median(u)), ("second half", u >= np.median(u))):
    Ts = [(part(C.on_at(A, T), m)[0], T) for T in np.arange(3, 60, .5) if part(C.on_at(A, T), m)[1] <= .2 and C.on_at(A, T)[m].sum() >= 10]
    T = max(Ts)[1]; s, w = part(C.on_at(A, T), ~m); print(f"limit set on {name}: {T}; on the other half shown {s:.2f}, wrong {w:.2f}")
src = inspect.getsource(H.focus_side_fullband); a = 'nf = len(freqs)'; ns = dict(H.__dict__)
# empty radar: no echo at all, same noise. The level is still set against the outer wall of the real scan.
B = []
for s in ("west", "east"):
    q = dict(np.load(f"results/neon/raw_hollow_G502_{s}_d100_noext_fb40.npz"))
    rng = np.random.default_rng(1); sig = np.abs(q["H_hollow"]).mean()
    for k, amp in enumerate((1e-3,)):
        q["H_hollow"] = amp * sig * (rng.standard_normal(q["H_hollow"].shape) + 1j * rng.standard_normal(q["H_hollow"].shape))
    np.savez(f"{sys.argv[1]}/empty_{s}.npz", **q)
    _, x, d, M, _ = H.focus_side_fullband(f"{sys.argv[1]}/empty_{s}.npz", "G502", s); Ai = np.array([np.interp(15. - v if s == "east" else v, d, M[np.argmin(np.abs(x - z))], left=np.nan, right=np.nan) for z in u]); B.append(Ai - np.nanmedian(Ai))
E_ = np.nan_to_num(np.fmax(*B), nan=-999.); h, d, w, tot = C.count(C.on_at(E_, T20), WL); print(f"empty radar (random echo only), same limit {T20}: {d:.1f} m drawn")
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams["font.family"] = "serif"
fig, ax = plt.subplots(1, 2, figsize=(10, 4), dpi=130, sharey=True)
i, j = np.nonzero(C.on_at(A, T20))
for p, title in zip(ax, ("True inner walls (grey bar: doorway)", "Drawn from echoes (simulated, yard removed)")):
    p.set_title(title, fontsize=10); p.set_xlim(0, 15); p.set_xlabel("depth from west wall (m)")
for w in WL:
    if w["axis"] != "y": continue
    ax[0].plot([w["at"]] * 2, [w["a"], w["b"]], "k", lw=2)
    for a_, b_ in w["doors"]: ax[0].plot([w["at"]] * 2, [a_, b_], color="#bbbbbb", lw=5)
ax[1].plot(v[j], u[i], "s", color="#b3261e", ms=2.5); ax[0].set_ylabel("along the walk (m)"); plt.tight_layout(); plt.savefig("docs/debate/agents/crane/walls_vs_truth.png")
