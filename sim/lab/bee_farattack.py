"""Bee: attack on the 20 m plan ranking (bee_farplan.py, frozen 992ea713, its maps and score reused unchanged). Simulated.
Controls, rivals only (the true plan absent, which is what an officer has), a longer made-up list. Usage: VILLA=G502 python sim/lab/bee_farattack.py front <scan.npz>"""
import sys
src = open("sim/lab/bee_farplan.py").read().split("for label, S in")[0]; exec(src)
exec("def seg(" + open("sim/lab/ant_plan.py").read().split("def seg(")[1].split("\nimport os")[0]); near = B.near
import villa_gen as VG
S = {side: (u, G_, E)}; ax = "x" if side in ("front", "back") else "y"
rivals = [P_ for n_, P_ in C if n_ != "mirror"]; more = []
t0 = time.time()
for n in range(2000, 2800):
    if time.time() - t0 > 35: break
    q = VG.make(n); more.append(plan(q["WALLS"][4:], q["OUT"]["depth"]))
F = np.array([fit(p, S) for p in rivals]); Fm = np.array([fit(p, S) for p in more]); A = np.r_[F, Fm]; allp = rivals + more; f0 = fit(true, S)
top = np.sort(F)[::-1]
print(f"{v} {side}: true {f0:.2f} dB, rank {1 + (F > f0).sum()} of 201; with {len(more)} more made-up plans rank {1 + (A > f0).sum()} of {len(A) + 1} | without the truth: best {top[0]:.2f}, second {top[1]:.2f}, gap {top[0] - top[1]:.2f} dB")
for sh in (-1., 1.):
    g = fit([(a, at + sh, p, q, d) for a, at, p, q, d in true], S); print(f"  control, true plan shifted {sh:+.0f} m: {g:.2f} dB, rank {1 + (F > g).sum()} of 201")
Ec = E.copy()
for a, at, p, q, d in true:
    if a == ax: j = np.abs(G_ - (at if side in ("west", "front") else 0)) <= .4; Ec[np.ix_((u > p) & (u < q), j)] = np.nanmedian(E)
for name, M2 in (("inner walls cut out of the map (at their true places)", Ec), ("lanes shuffled along the walk", E[np.random.default_rng(3).permutation(len(u))])):
    S2 = {side: (u, G_, M2)}; F2 = np.array([fit(p, S2) for p in rivals]); t2 = np.sort(F2)[::-1]; g = fit(true, S2)
    print(f"  control, {name}: true {g:.2f} dB, rank {1 + (F2 > g).sum()} | still a winner: {t2[0]:.2f} dB, gap {t2[0] - t2[1]:.2f} dB")
def near_truth(p): r, w, t = right_wrong(p, true, Dp); fr = right_wrong([q for q in p if q[0] == ax], [q for q in true if q[0] == ax], Dp); return r, w, t, fr[0], fr[1], fr[2]
R_ = np.array([near_truth(p) for p in allp])
for name, k in (("200 list", int(np.argmax(F))), (f"{len(A)} list", int(np.argmax(A)))):
    r, w, t, fr, fw, ft = R_[k]; print(f"  truth absent, winner of the {name}: walls within 0.3 m {r:.1f} of {t:.1f} m, {w:.1f} m drawn wrong | walls this side faces {fr:.1f} of {ft:.1f} m, {fw:.1f} m wrong")
m = np.median(R_, 0); print(f"  an average made-up plan, no radar: {m[0]:.1f} of {m[2]:.1f} m right, {m[1]:.1f} wrong | facing {m[3]:.1f} of {m[5]:.1f} m, {m[4]:.1f} wrong")
k = np.argsort(-A)[:10]; print(f"  ten best together: median right {np.median(R_[k, 0]):.1f} m, wrong {np.median(R_[k, 1]):.1f} m")
