"""Corner table from field_cases.py: full field against the tracer with rim_pairs, without, and with the corner term (WEDGE). Echo within 0.35 m of the edge distance of each receiver, dB under the plain 20 cm wall peak, mean over 9 receivers; error per receiver in brackets (smallest to largest). Simulated."""
import os, sys, json, re; os.environ.update(VILLA="G501", HARD="1", ELEMENT="iso"); sys.path[:0] = ["sim", "sim/lab"]; sys.argv = ["x", "none"]; import numpy as np
S = os.environ["TMPDIR"]; F = np.linspace(1.6e9, 4.8e9, 401); C = 299792458.; w = np.hanning(401); R = np.arange(.3, 5.2, .01); Z = np.exp(2j * np.pi * np.outer(R, F) * 2 / C) / w.sum(); d = R - 1.8; f_ = lambda n: (np.load(f"{S}/fld_{n.replace(' ', '_')}.npy") * w) @ Z.T; t_ = lambda n, g: (np.load(f"{S}/trc_{n.replace(' ', '_')}{g}.npy") * w) @ Z.T * np.sqrt(2 * R); ref = np.sqrt((abs(f_("plain wall")[:, abs(d) < .3]).max(1) ** 2).mean()); out = {}
RX = np.linspace(.1, .9, 9); side = lambda n: float(re.search(r"([\d.]+) m( aside|$|,| beside)", n).group(1)) if re.search(r"([\d.]+) m( aside|$|,| beside)", n) and "box" not in n else .2
def win(n):                                                        # window around the edge echo of each receiver: the edge is at a = 0, y = 0; a fixed window of -0.3 to 0.4 m lost it from 1 m aside on (found 12:49)
    if "box" in n: return np.repeat(((d > -.3) & (d < .4))[None], 9, 0)
    a = side(n); r0 = (np.hypot(a, 1.8) + np.hypot(a + RX, 1.8)) / 2; return abs(R[None] - r0[:, None]) < .35
pw = lambda q, m: np.array([(abs(q[i, m[i]]) ** 2).mean() for i in range(9)]); l = lambda q: 10 * np.log10(pw(q, M).mean()) - 20 * np.log10(ref); e = lambda q: 10 * np.log10(pw(q, M))
print(f"{'':52s} full    {os.environ.get('TAGS', ',_norp,_wedge,_thin,_both')}")
for n in ("metal corner", "metal corner, 1 m aside", "metal corner, field across", "metal corner, field across, 1 m aside", "two wood sheets, one corner", "two wood sheets, one corner, 1 m aside", "two wood sheets, one corner, field across", "two wood sheets, one corner, field across, 1 m aside", "wooden box 0.6 m", "wood 2 cm, end 0.2 m beside the sender", "wood 2 cm, end beside the sender, 1 m aside", "wood 2 cm, end beside the sender, field across", "wood 2 cm, end beside the sender, field across, 1 m aside", "10 cm wall, end beside the sender", "20 cm wall, end 0.3 m beside the sender", *(f"unseen {q}{t}" for q in ("metal corner, 0.5 m", "wood, one corner, 0.5 m", "wood 2 cm end, 0.5 m", "wood 2 cm end, 1.4 m", "wood 4 cm (small as wood 2 cm) end, 0.5 m", "10 cm wall end, 0.6 m") for t in ("", ", field across")), *(f"door leaf (wood 2 cm skins) end, {q} m{t}" for q in (.5, 1.0) for t in ("", ", field across"))):
    try: f = f_(n)
    except FileNotFoundError: continue
    M = win(n)
    s = f"{n:52s} {l(f):5.1f}"; out[n] = dict(full=round(float(l(f)), 1))
    for g in os.environ.get("TAGS", ",_norp,_wedge,_thin,_both").split(","):
        try: t = t_(n, g); x = e(t) - e(f); s += f"  {l(t):5.1f} [{x.min():+5.1f} {x.max():+5.1f}]"; out[n][g or "pairs"] = round(float(l(t)), 1)
        except FileNotFoundError: pass
    print(s)
json.dump(out, open("results/oneside/around/profile/corner_table.json", "w"))
