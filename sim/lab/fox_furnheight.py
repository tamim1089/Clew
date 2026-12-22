"""Fox: does the level per antenna row tell the top height of a named spot? G502 west. Rule fixed in docs/debate/agents/fox/furniture.md. SIMULATED."""
import sys, os, numpy as np
from scipy.special import fresnel
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import things_score as T
Hs = T.house_from_villa("G502"); box = {p["name"]: p["box"] for p in Hs["pieces"]}
SPOTS = [(n, box[n][0], box[n][2], box[n][3], c) for n, c in (("sofa_long", "low"), ("oven", "low"), ("chair_1", "low"), ("bookshelf", "tall"), ("mirror_4", "tall"))]
SPOTS += [("wall g_y_step", 8.753, 7.45, 7.95, "wall"), ("dining_table", box["dining_table"][0], box["dining_table"][2], box["dining_table"][3], "table")]
ROWS = {0.5: "low_v1_base", 0.8: "low_v1_base", 1.2: "low_v1_base", 1.5: "low_v1_base", 2.0: "d100_noext_fb40", 2.3: "d100_noext_fb40"}
lev = {s[0]: [] for s in SPOTS}
for h, tag in ROWS.items():
    S = T.load(f"results/neon/raw_hollow_G502_west_{tag}.npz", 1)
    m = (np.abs(S["tx"][:, 2] - h) < 0.01) & (np.abs(S["rx"][:, 2] - h) < 0.01)
    P, dL, f0 = T.compress(S["H"][m], S["f"]); tx, rx = S["tx"][m], S["rx"][m]; every = np.ones(len(tx), bool)
    f = lambda u, d: np.abs(T.focus_column([P], dL, f0, tx, rx, S["a"], u, d, np.full(len(d), h), every)[0])
    ref = np.median([f(u, np.arange(-0.05, 0.051, 0.01)).max() ** 2 for u in np.arange(1.0, Hs["D"] - 1.0, 0.25)])
    for n, x, y0, y1, _ in SPOTS:
        best = max(f(u, np.arange(x - 0.1, x + 0.251, 0.02)).max() ** 2 for u in np.arange(y0 + 0.1 * (y1 - y0), y1 - 0.1 * (y1 - y0) + 1e-9, 0.05))
        lev[n].append(10 * np.log10(best / ref))
hs = np.array(list(ROWS))
def model(H, R):
    v = (hs - H) * 2 / np.sqrt(0.0937 * R); Si, C = fresnel(v)
    return np.maximum(10 * np.log10(((0.5 - C) ** 2 + (0.5 - Si) ** 2) / 2), -25)
right = 0
for n, x, y0, y1, c in SPOTS:
    L = np.array(lev[n]); tops = np.arange(0.4, 3.51, 0.05)
    err = [np.sum((L - M - np.mean(L - M)) ** 2) for M in (model(H, 1 + x) for H in tops)]
    H = tops[int(np.argmin(err))]; got = "low" if H < 1.3 else "tall" if H <= 2.6 else "wall"
    right += got == c
    print(f"{n:14s} true {c:5s} | rows 0.5 0.8 1.2 1.5 2.0 2.3: " + " ".join(f"{v:4.0f}" for v in L) + f" | fitted top {H:.2f} m -> {got} | misfit {np.sqrt(min(err) / 6):.1f} dB")
print(f"right class: {right} of 6 (table not counted)")
