"""Raven: a wrong outside model (shift and strength per standing place) fitted back from the scan alone. G502 east and west, 1.0 m, simulated.
case = <error mm>:<err>:<fit>[:<curtain dB, same everywhere, known to the model>]   err: one = one shift per place; two = garden and neighbour parts wrong separately; rough<n> = one plus n mm (3 if not given) per antenna pair
                                fit: place = shift and strength per standing place; half = per 0.5 m of walk; two = per place for each of the two parts; none = no fit
Strength error is always 1 to 3 dB, sign random. The fit looks only at echoes 1.3 to 12 m behind the outer wall."""
import os, sys, tempfile
sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, claude_p1_score4 as S4, neon_hood_reconstruct as H
C = 299792458.; D = "results/neon/raw_hollow_G502_%s_d100_%s_fb40.npz"; T = tempfile.mkdtemp(); A0 = 1.0; N = 4096; INFO = {}
def rng_of(a): f = a["freqs"]; return np.arange(N) * C / (N * (f[1] - f[0])) / 2
def gate(x, r, lo, hi, edge=.15):
    g = np.clip((r - lo) / edge + .5, 0, 1) * np.clip((hi - r) / edge + .5, 0, 1); return np.fft.fft(np.fft.ifft(x, N, axis=1) * g, axis=1)[:, :x.shape[1]]
def focus(s, a, h):
    d = {k: a[k] for k in a.files}; d["H_hollow"] = h; p = f"{T}/raw_hollow_G502_{s}_f.npz"; np.savez(p, **d); r = H.focus_side_fullband(p, "G502", s); os.remove(p); return r[1], r[2], r[3]
def walls(s, x, d, M):
    import villa as V; out = {}; dI = .1 * (np.sqrt(V.HB_EPS * V.EPSF.get("in", 1.)) - 1); Dp = V.OUT["depth"]
    W = [(w, w["at"] if s == "west" else 15. - w["at"]) for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == "y"]
    has = [(x > w["a"]) & (x < w["b"]) & ~np.any([(x > u - .2) & (x < v + .2) for u, v in w["doors"]] + [np.zeros(len(x), bool)], 0) for w, p in W]
    for n, (w, p) in enumerate(W):
        order = sum(has[m].astype(int) * (W[m][1] < p - .02) for m in range(len(W))); v = [np.nanmax(M[i][np.abs(d - (p + dI * order[i])) <= .2]) for i in np.flatnonzero(has[n]) if np.isfinite(M[i][np.abs(d - (p + dI * order[i])) <= .2]).any()]
        out[w["name"]] = float(np.median(v)) if v else -999.
    return out
def run(s, kind):
    p4 = kind.split(":"); mm, err, fit = p4[:3]; mm = float(mm) * 1e-3; cur = 10 ** (-float(p4[3]) / 20) if len(p4) > 3 else 1.; a, b = np.load(D % (s, "none")), np.load(D % (s, "noext")); A = a["H_hollow"].astype(complex); B = b["H_hollow"].astype(complex); Y = (A - B) * cur; A = B + Y; f = a["freqs"]; r = rng_of(a)
    u = np.round(a["tx"][:, 0], 2); us, ip = np.unique(u, return_inverse=True); g = np.random.default_rng(11 if s == "west" else 12)
    late = lambda e: np.exp(-4j * np.pi * f[None] * e[:, None] / C); db = lambda: 10 ** (g.uniform(1, 3, len(us)) * g.choice([-1, 1], len(us)) / 20)
    near = gate(Y, r, -1, A0 + 3.5); parts = [near, Y - near] if err == "two" else [Y]
    models = [q * (db()[ip] * 1.)[:, None] * late(g.normal(0, mm, len(us))[ip]) for q in parts]
    if err.startswith("rough"): models = [m * late(g.normal(0, float(err[5:] or 3) * 1e-3, len(u))) for m in models]
    Ag = gate(A, r, A0 + 1.3, A0 + 12)
    if fit == "two" and len(models) == 1: n0 = gate(models[0], r, -1, A0 + 3.5); models = [n0, models[0] - n0]
    if fit != "two": models = [sum(models)]
    blk = ip if fit in ("place", "two") else np.unique(np.floor((u - u.min()) / .5), return_inverse=True)[1]
    out = A.copy(); dl = np.arange(-.1, .1001, .0005); S = np.exp(-4j * np.pi * np.outer(dl, f) / C); total = np.zeros_like(A)
    if fit == "none": total = models[0]
    else:
        for k in np.unique(blk):
            m = blk == k; done = [np.zeros_like(A[m]) for _ in models]
            for turn in range(3 if len(models) > 1 else 1):
                for j, mod in enumerate(models):
                    res = Ag[m] - sum(gate(done[i], r, A0 + 1.3, A0 + 12) for i in range(len(models)) if i != j) if len(models) > 1 else Ag[m]
                    q = mod[m]; c = np.real(S.conj() @ (q.conj() * res).sum(0)); i = int(np.argmax(c)); Mi = q * S[i][None]; Mg = gate(Mi, r, A0 + 1.3, A0 + 12)
                    al = max(np.real(np.vdot(Mg, res)) / np.real(np.vdot(Mg, Mg)), 0.); done[j] = al * Mi
            total[m] = sum(done)
    out = A - total; win = np.hanning(len(f)); e = lambda z: (np.abs(np.fft.ifft(z * win, N, axis=1))[:, (r > A0 + 1.3) & (r < A0 + 9)] ** 2).sum()
    x, d, M = focus(s, a, out); ref = walls(s, *focus(s, a, B)); got = walls(s, x, d, M)
    INFO.setdefault(kind, {})[s] = (10 * np.log10(e(Y) / e(Y - total)), {k: ref[k] - got[k] for k in ref}, ref)
    return x, d, M
if __name__ == "__main__":
    for k in sys.argv[1:]:
        S4.score(run, k)
        for s, (rem, lost, ref) in INFO[k].items(): print(f"  {k} {s}: outside removed {rem:.1f} dB; wall level lost (dB, + = weaker): " + ", ".join(f"{n} {v:+.1f}" for n, v in lost.items() if ref[n] > -900), flush=True)
