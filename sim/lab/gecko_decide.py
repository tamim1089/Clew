"""Gecko: decide test rows from the saved echoes (G501, G502, 32 places, simulated, before the edge repair). Rate table of claude_p6_power.py.
Longer listens are a rescale: ASSUMES evidence grows with time, so these are best cases. Calculated.
Predictions written before the first run: at 600 s sitting < 0.5 and lying < 0.2; 7.5 s standing < 0.5; losing one side costs standing < 0.2."""
import glob, json, numpy as np
R = "results/oneside/around/people/v4/s3/"
E, P, S = [], [], []
for q in sorted(glob.glob(R + "echo/own_*.jsonl")):
    for l in open(q):
        j = json.loads(l)
        if "own" in j and j.get("body") == -11.0:
            side = np.load(R + f"cover_{j['villa']}_{j['floor']}.npz")["stops"][:, 0].astype(int)
            for post, o in zip(j["post"], j["own"]): E.append(np.asarray(o, float)); P.append(str(post)); S.append(side)
E, P, S = np.array(E), np.array(P), np.array(S); assert E.shape == S.shape
edge, rate = [0, 20, 40, 80, 160, 1e99], np.array([0, 1 / 17, 7 / 23, 8 / 13, 1])
def found(T, gain=0, drop=()):
    s = (E * ~np.isin(S, drop)).sum(1) * T / 120 * 10 ** (gain / 10); r = rate[np.searchsorted(edge, s, side="right") - 1]
    return {k: round(float(r[P == k].mean()), 2) for k in ("standing", "sitting", "lying")}
print(len(E), "people", {k: int((P == k).sum()) for k in set(P)})
for gain in (0, 9):
    for T in (7.5, 120, 600): print(f"gain {gain} dB, {T} s a place:", found(T, gain))
for k in (0, 9):
    p = found(600, k)["sitting"]; print(f"gain {k}: 4 seated at 600 s, expected found {4 * p:.1f}, all four {p ** 4:.4f} (independent)")
for drop in ((0,), (1,), (2,), (3,), (0, 2), (1, 3), (0, 1), (2, 3)): print("without sides", [("front", "back", "west", "east")[d] for d in drop], found(120, 0, drop))
# P11.1.10: size of a 390 px floor plan picture made from the page data
import io
from PIL import Image, ImageDraw
d = json.load(open("app/villas/G119.json")); W, D = d["width"], d["depth"]; k = 370 / W
im = Image.new("RGB", (390, int(2 * D * k) + 60), "#f6f2ea"); g = ImageDraw.Draw(im)
for n, F in enumerate(d["floors"]):
    y0 = 20 + n * (D * k + 20)
    g.rectangle([10, y0, 10 + W * k, y0 + D * k], outline="black", width=3); g.text((12, y0 - 14), f"floor {n}, unmarked area = unknown, scan 00:00", fill="black")
    for ax in ("x", "y"):
        for at, a, b in F["found"][ax]: g.line([(10 + a * k, y0 + at * k), (10 + b * k, y0 + at * k)] if ax == "x" else [(10 + at * k, y0 + a * k), (10 + at * k, y0 + b * k)], fill="black", width=4)
b = io.BytesIO(); im.save(b, "PNG", optimize=True); print("plan picture 390 px:", len(b.getvalue()), "bytes")
