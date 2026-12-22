"""Do low antenna rows lift one side of G502, and do they still show what the 2.3 m row shows? Simulated. Truth only scores, and picks the limit (best case).
Run: ... crane_low.py <side east|west> <low row scan.npz>        Also prints which walls the 1 % wrong marks show (no arguments needed for that: ... crane_low.py sure)"""
import sys, inspect; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_controls as C, neon_hood_reconstruct as H
u, v, WL = C.u, C.v, C.WL; W, at, has, hd = C.truth(WL)
src = inspect.getsource(H.focus_side_fullband); a = 'a_dist = float(q["dist"])'; assert a in src
ns = dict(H.__dict__); exec(src.replace(a, a + '\n    if ZT:\n        m = np.isclose(tx[:,2], ZT, atol=.05) & np.isclose(rx[:,2], ZT, atol=.05); H, tx, rx = H[m], tx[m], rx[m]'), ns)
def amap(f, side, zt=None):
    ns["ZT"] = zt; _, x, d, M, _ = ns["focus_side_fullband"](f, "G502", side)
    A = np.array([np.interp(15. - v if side == "east" else v, d, M[np.argmin(np.abs(x - q))], left=np.nan, right=np.nan) for q in u])
    return np.nan_to_num(A - np.nanmedian(A), nan=-999.)
def seen(on): return np.array([[bool(has[n, k]) and bool((np.abs(v[on[k]] - at[n]) <= .2).any()) for k in range(len(u))] for n in range(len(W))])
def per_wall(S): return ", ".join(f"{W[n]['name']} {S[n].sum()*.1:.1f}/{has[n].sum()*.1:.1f} m" for n in range(len(W)))
if __name__ == "__main__":
    if sys.argv[1] == "sure":
        A = C.marks_A()
        for forgive in (False, True):
            sh, T, d, w = C.best(A, WL, .01, forgive); S = seen(C.on_at(A, T))
            print(f"1 % wrong{', doorways forgiven' if forgive else ''}: limit {T}, shown {sh:.2f} = {S.sum()*.1:.1f} of {has.sum()*.1:.1f} m; {per_wall(S)}; {d:.1f} m drawn")
        sys.exit()
    side, low = sys.argv[1], sys.argv[2]; q = np.load(low)
    print(f"low file {low}: dist {float(q['dist'])} m, rows {sorted({round(float(z), 2) for z in q['tx'][:, 2]})}, variant {q['variant'] if 'variant' in q.files else '?'}")
    base = f"results/neon/raw_hollow_G502_{side}_d100_%s_fb40.npz"; marks = {}
    for yard in ("noext",):  # the low scans are traced without the yard (neon_p5p6_lowrows.py), so compare like with like
        marks[f"2.0+2.3 m rows, {yard}"] = amap(base % yard, side); marks[f"2.3 m row only, {yard}"] = amap(base % yard, side, 2.3)
    marks["low rows"] = amap(low, side)
    marks["low + 2.3 m row joined"] = np.fmax(marks["low rows"], marks["2.3 m row only, noext"])
    Ss = {}
    for name, A in marks.items():
        sh, T, d, w = C.best(A, WL); s1 = C.best(A, WL, .01)[0]; Ss[name] = seen(C.on_at(A, T)) if T is not None else np.zeros_like(has)
        print(f"{name:40s} shown {sh:.2f} at 0.20 wrong, {s1:.2f} at 0.01 | {per_wall(Ss[name])}")
    for yard in ("noext",):
        h = Ss[f"2.3 m row only, {yard}"]; l = Ss["low rows"]
        print(f"of the {h.sum()*.1:.1f} m the 2.3 m row shows ({yard}), low rows also show {(h & l).sum()*.1:.1f} m; low rows add {(l & ~h).sum()*.1:.1f} m")
