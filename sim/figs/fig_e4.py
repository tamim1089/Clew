"""E4 as cut-paper: rebuilt walls painted on the ground-floor plan (red cubes), missed walls dashed, for no
compensation, delay compensation and delay + 31 dB gain. Second figure: image strength across the two long
inner walls, drawn on a strip of the plan."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import figstyle as S
import paper as P
import building as B
import e4_image as E
import matplotlib.pyplot as plt
from scipy.ndimage import distance_transform_edt

ROOT = P.ROOT; D = os.path.join(P.INPUTS, "e4")
res = json.load(open(os.path.join(ROOT, "results/e4/e4.json")))
NAME = {"none": "(a) No compensation", "phys": "(b) Delay compensation", "amp": "(c) Delay + 31 dB gain"}
xc2 = 0.5 * (E.XE2[:-1] + E.XE2[1:]); yc2 = 0.5 * (E.YE2[:-1] + E.YE2[1:])
cap = []


def img(z, mode, comp):
    return np.load(os.path.join(D, f"img_z{z}_{mode}_{comp}.npy"))


def missed_fn(pred):
    d = distance_transform_edt(~pred) * E.CUBE if pred.any() else np.full(pred.shape, 99.0)
    def f(x, y):
        i = int(np.clip(np.searchsorted(E.XE2, x) - 1, 0, len(xc2) - 1)); j = int(np.clip(np.searchsorted(E.YE2, y) - 1, 0, len(yc2) - 1))
        return d[i, j] > 0.30
    return f


z = 1.5
lay = json.load(open(os.path.join(D, "layered.json")))
inner10 = ((E.XC > 0.45) & (E.XC < 11.55))[:, None] & ((E.YC > 0.45) & (E.YC < 7.55))[None, :]
inner20 = ((xc2 > 0.45) & (xc2 < 11.55))[:, None] & ((yc2 > 0.45) & (yc2 < 7.55))[None, :]
true = E.truth(z)
pred1, _ = E.walls_from_image(img(z, "intra", "phys"))
LAY = "amp"                                              # layer 2 with delay + wall-loss gain: fewest missed
pred2, _ = E.walls_from_image(np.where(inner10, img(z, "layer2", LAY), 0)); pred2 &= inner20
predL = pred1 | pred2
rl = lay[f"z{z}_{LAY}"]
assert abs(E.score(predL, true)["missed_frac"] - rl["missed_frac"]) < 0.002   # same map as sim/e4_image.layered()
miss_pct = int(np.floor(rl["inner_missed_frac"] * 100 + 0.5 + 1e-9))   # 0.805 -> 81, found = 19: one rounding
inner_found = 100 - miss_pct

fig = plt.figure(figsize=(S.COL2, 6.4))
panels = [("none", "(a) No compensation", None), ("phys", "(b) Delay compensation", None),
          ("amp", "(c) Delay + 31 dB gain", None), ("layer", "(d) Layer by layer: second image gated after the outer wall", predL)]
for n, (comp, name, given) in enumerate(panels):
    col, row = n % 2, n // 2
    ax = fig.add_axes([0.075 + col * 0.49, 0.56 - row * 0.48, 0.43, 0.378])
    ax.set_xlim(-3.4, 15.4); ax.set_ylim(-3.4, 11.4); ax.set_aspect("equal")
    pred = given if given is not None else E.walls_from_image(img(z, "intra", comp))[0]
    P.plan(ax, z, missed=missed_fn(pred), step=P.step_for(ax, 0.025), seed=n)
    P.trucks(ax, lw=0.6)
    for msk, colr in ((pred1 if given is not None else pred, S.ACCENT), ((pred2 & ~pred1) if given is not None else None, S.SOFT)):
        if msk is None:
            continue
        ii, jj = np.nonzero(msk)
        for i, j in zip(ii, jj):
            ax.add_patch(plt.Rectangle((xc2[i] - 0.09, yc2[j] - 0.09), 0.18, 0.18, fc=colr, ec="none", zorder=5))
    P.person(ax, B.PEOPLE[0], side="below")
    r = rl if given is not None else res[f"z{z}_intra_{comp}_global"]
    ax.set_xticks([0, 4, 8, 12]); ax.set_yticks([0, 4, 8])
    P.ruler(ax, x=True, y=(col == 0), xlabel="East (m)" if row == 1 else None, ylabel="North (m)" if col == 0 else None)
    stats = f"missed {r['missed_frac']:.0%}, ghosts {r['ghost_frac']:.0%}"
    if given is not None:
        stats += f"; inner walls missed {miss_pct}%"
    ax.text(0.0, 1.015, f"{name}\n{stats}", transform=ax.transAxes, fontsize=9, va="bottom", linespacing=1.3)
    if comp == "phys":
        P.lab(ax, "inner walls\nnot found", (8.0, 3.5), (8.2, 1.4), ha="center", va="center")
        P.lab(ax, "cubes sit 20–40 cm outside", (9.0, 8.5), (6.0, 9.9), ha="center", va="center")
    if comp == "amp":
        P.lab(ax, "spots at the\ndoor gaps", (4.0, 3.0), (5.8, 1.5), ha="left", va="center")
        P.lab(ax, "streak with no wall under it", (10.3, 4.4), (6.0, 9.9), ha="center", va="center")
    if comp == "layer":
        ii, jj = np.nonzero(pred2 & ~pred1); k = np.argmin(np.hypot(xc2[ii] - 6.0, yc2[jj] - 3.5))
        P.lab(ax, "added by layer 2", (xc2[ii[k]], yc2[jj[k]]), (6.0, 9.9), ha="center", va="center")
P.title(fig, f"Echo maps find the outer walls and only {inner_found}% of inner wall",
        "Red: 20 cm cubes the −12 dB rule calls wall. Blue in (d): cubes added by layer 2.\n"
        "Dashed: true wall with no cube within 30 cm.")
P.foot(fig, "Ground floor, same-truck pairs from all four truck rows (dots), 1–3 GHz (401 steps). Simulated (Sionna RT), drawn to scale.")
cap.append(("e4_plan", S.save(fig, "e4_plan"),
            f"Rebuilt walls painted on the ground-floor plan, same-truck pairs, fixed -12 dB rule. With no compensation or delay "
            f"compensation the cubes sit along the outer walls ({res['z1.5_intra_none_global']['missed_frac']:.0%} and "
            f"{res['z1.5_intra_phys_global']['missed_frac']:.0%} of wall missed) and no inner wall is found. With 31 dB of extra gain "
            f"{res['z1.5_intra_amp_global']['missed_frac']:.0%} is missed; the brightest spots sit at the door gaps. Layer by layer "
            f"(each echo gated just after its truck's outer wall, imaged again with gain) adds cubes on inner walls: "
            f"{rl['missed_frac']:.0%} missed overall, {miss_pct}% of inner wall missed (100% with layer 1 alone), "
            f"ghosts {rl['ghost_frac']:.0%}. Simulated."))

# --- 2. image strength across the two long inner walls, laid on a strip of the plan
fig = plt.figure(figsize=(S.COL2, 3.5))
ax = fig.add_axes([0.075, 0.17, 0.91, 0.68])
ax.set_xlim(-0.4, 12.4); ax.set_ylim(1.3, 6.4); ax.set_aspect("equal")
P.plan(ax, z, step=P.step_for(ax, 0.03))
X0S = 6.6; SC = 0.09                                    # strength axis: x = X0S + (dB + 60) * SC  (m per dB)
offs = {}
for comp, kw in (("none", dict(c=S.BASE, ls="--", lw=0.9)), ("phys", dict(c=S.ACCENT, lw=1.4))):
    a = np.abs(img(z, "intra", comp)); a /= a.max()
    sel = (E.XC > 0.2) & (E.XC < 11.8)
    for w in B.WALLS:
        if w["name"] in ("g_y3.5", "g_y5.0"):
            for d0, d1 in w["doors"]:
                sel &= ~((E.XC > d0 - 0.1) & (E.XC < d1 + 0.1))
    prof = 10 * np.log10((a[sel] ** 2).mean(0) + 1e-12)
    m = (E.YC > 2.3) & (E.YC < 6.3)
    ax.plot(X0S + (np.clip(prof[m], -60, 0) + 60) * SC, E.YC[m], zorder=6, **kw)
    if comp == "phys":
        for wn, at in (("g_y3.5", 3.5), ("g_y5.0", 5.0)):
            win = np.abs(E.YC - at) <= 0.6; k = np.argmax(np.where(win, prof, -1e9)); offs[wn] = (E.YC[k] - at) * 100
            ax.plot(X0S + (prof[k] + 60) * SC, E.YC[k], "o", c=S.ACCENT, ms=3.5, zorder=7)
            P.lab(ax, f"peak {abs(offs[wn]):.0f} cm off", (X0S + (prof[k] + 60) * SC, E.YC[k]), (9.9, at + 0.3), va="bottom")
for db in (-60, -40, -20):
    ax.plot([X0S + (db + 60) * SC] * 2, [2.12, 2.22], c=S.INK, lw=0.8)
    ax.text(X0S + (db + 60) * SC, 1.98, f"{db:d} dB".replace("-", "−"), ha="center", va="top", fontsize=9)
ax.plot([X0S, X0S + 60 * SC], [2.17, 2.17], c=S.INK, lw=0.8)
ax.text(X0S, 1.62, "image strength, averaged along each wall", fontsize=9, va="top")
ax.plot([0.5, 1.1], [6.14, 6.14], c=S.BASE, ls="--", lw=0.9); ax.text(1.25, 6.14, "no compensation", fontsize=9, va="center")
ax.plot([0.5, 1.1], [5.74, 5.74], c=S.ACCENT, lw=1.4); ax.text(1.25, 5.74, "delay compensation", fontsize=9, va="center")
ax.set_xticks([0, 2, 4, 6, 8, 10, 12]); ax.set_yticks([2, 3.5, 5, 6])
P.ruler(ax, x=True, y=True, xlabel="East (m)", ylabel="North (m)")
ax.text(0.3, 3.70, "brick wall at 3.5 m", fontsize=9, va="bottom"); ax.text(0.3, 5.20, "brick wall at 5.0 m", fontsize=9, va="bottom")
P.title(fig, f"Delay compensation peaks {max(abs(v) for v in offs.values()):.0f} cm from the two long inner walls",
        "Without it, the image across each wall is a row of peaks about 0.7 m apart.", dy=0.07)
P.foot(fig, "Ground-floor strip, same-truck pairs. Strength in dB below the image maximum. Simulated (Sionna RT), drawn to scale.")


def peak_offset_cm(a, w):
    along, across = (E.XC, E.YC) if w["axis"] == "x" else (E.YC, E.XC)
    A = a if w["axis"] == "x" else a.T
    sel = (along > w["a"] + 0.2) & (along < w["b"] - 0.2)
    for d0, d1 in w["doors"]:
        sel &= ~((along > d0 - 0.1) & (along < d1 + 0.1))
    prof = (A[sel] ** 2).mean(0); win = np.abs(across - w["at"]) <= 0.6
    return (across[win][np.argmax(prof[win])] - w["at"]) * 100


ao = {w["name"]: peak_offset_cm(np.abs(img(z, "intra", "phys")), w) for w in B.WALLS if w["name"].startswith("g_")}
cap.append(("e4_inner_walls", S.save(fig, "e4_inner_walls"),
            f"Image strength across the long inner walls, drawn on the plan strip. With delay compensation one peak sits "
            f"{abs(ao['g_y3.5']):.0f} cm from the wall at 3.5 m and {abs(ao['g_y5.0']):.0f} cm from the wall at 5.0 m; without it the "
            f"profile is a row of peaks about 0.7 m apart. For the short walls the peaks sit {abs(ao['g_x5.0']):.0f}, {abs(ao['g_x4.0']):.0f} "
            f"and {abs(ao['g_x6.5']):.0f} cm off (x = 5.0, 4.0, 6.5 m; strongest point within 60 cm). Simulated."))
with open(os.path.join(S.OUT, "captions_e4.md"), "w") as fh:
    for name, _, c in cap:
        fh.write(f"- {name}.png: {c}\n")
print("ok", {k: round(v) for k, v in ao.items()})
