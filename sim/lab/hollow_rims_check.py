"""Checks of sim/hollow_rims.py. form: own S, M, R, T against Sionna's strength for edge paths with one touch (iso, G501 back). solid: table solid, others off must give H_hollow = H. Simulated."""
import os, sys; os.environ.update(VILLA="G501", HARD="1", SIDE="back", HOLLOW="1", ELEMENT="iso", DEDUPE="1"); os.environ.setdefault("FAST", "1"); sys.path[:0] = ["sim", "sim/lab"]; import numpy as np, walk_hollow as K, hollow as Q, around as A
K.YAW_DEG = A.YAW["back"]; os.environ["VILLA"] += "_hrc"; xml, objs = K.build("A_bnd"); K.PANEL_W = 99; D = A.DIST; ray = int(os.environ.get("RAYS", "300000")); tx = [(*p, "p") for p in A.to_house("back", [(6.1, -D, 2.), (9.0, -D, 2.)])]; rx = [(*p, "p") for p in A.to_house("back", [(x, -D, z) for x, z in ((6.4, 2.3), (8.7, 2.), (3.1, 2.), (11., 2.3))])]
K.run_window(xml, objs, tx, rx, 1, 1000); import hollow_rims as X; db = lambda a, b: 10 * np.log10((abs(a - b) ** 2).sum() / (abs(b) ** 2).sum() + 1e-30)
for pol in "VH":
    K.POL = pol; X.switch(K, True); Q.MODE = "solid"; Q.OTHERS = False; H, m = K.run_window(xml, objs, tx, rx, 4, ray); h2 = K.H_HOLLOW; print(pol, "solid table, others off: H_hollow - H", round(db(h2.reshape(H.shape), H), 1), "dB", X.COUNT, flush=True)
    H, m = K.run_window(xml, objs, tx, rx, 1, ray); L = X._S["last"]; k_ = X._S["args"]; a = np.abs(k_[5][:, 0])[L["p"]]; lam = Q.C0 / K.FC; w = lam / (4 * np.pi) / (4 * np.sqrt(2 * np.pi * 2 * np.pi / lam) * L["sb"]) / np.sqrt(L["s1"] * L["s2"] * (L["s1"] + L["s2"])) * abs(L["low"]); r = 20 * np.log10(a / w)
    for n_, g in (("free rim", ~L["jt"]), ("joint", L["jt"])):
        for e_, q in (("upright edge", L["soft"] > .5), ("level edge", L["soft"] < .5)) if pol == "V" else (("upright edge", L["soft"] < .5), ("level edge", L["soft"] > .5)):
            x = r[g & q]
            if len(x): b = np.abs(a[g & q]) ** 2; print(f"   {pol} {n_:9s} {e_:13s} {len(x):4d} paths: Sionna / own form, dB: middle {np.median(x):+.2f}, 10 to 90 % {np.percentile(x, 10):+.2f} to {np.percentile(x, 90):+.2f}; power mean {10 * np.log10(b.sum() / (b / 10 ** (x / 10)).sum()):+.2f}")
