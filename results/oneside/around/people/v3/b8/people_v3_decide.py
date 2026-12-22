"""Second half of the people detector: height of every mark from the FIRST echo at each antenna row, then person or low (cat, bounce near the floor), then the one-stop rule. Simulated.
Height: first-echo distances e1 (row 2.0 m) and e2 (row 0.6 m) give e1^2 - e2^2 = (2.0 - z)^2 - (0.6 - z)^2. Bounces come later than the body, so they do not spoil it.
Usage: python people_v3_decide.py <in .jsonl> <out .jsonl>    env ZCUT, FR, ONE     fields as people_sep.py; found = [x, y, evidence over the limit (log units), second best stop, height mark: 1 or more = person], plus height_m and kind"""
import sys, json, os, numpy as np
FR, ZCUT, ONE = float(os.environ.get("FR", 0.3)), float(os.environ.get("ZCUT", 0.6)), float(os.environ.get("ONE", 0)); near = lambda a, b: np.hypot(a[0] - b[0], a[1] - b[1]) <= 1


def height(i):
    """Middle value over the stops, each weighted by its strength over distance squared; None if no stop hears the body at both rows."""
    out = []
    for s, l in i["lead"].items():
        if not l: continue
        rr = l[0] + np.arange(-.9, .91, .02); e = []
        for q in (np.array(l[1]), np.array(l[2])):
            t = max(FR * q.max(), 6); k = [j for j in range(1, len(q) - 1) if q[j] >= t and q[j] >= q[j - 1] and q[j] >= q[j + 1]]
            if not k: break
            e.append(rr[k[0]])
        if len(e) == 2: out.append(((3.64 - (e[0] ** 2 - e[1] ** 2)) / 2.8, min(i["own"][int(s)], 100) / l[0] ** 2))
    if not out: return None
    z = np.array(sorted(out)); c = np.cumsum(z[:, 1]); return float(z[np.searchsorted(c, c[-1] / 2), 0])


def decide(r):
    F = []; H = []; K = []; I = []
    for f, i in zip(r["found"], r["info"]):
        z = height(i); stops = sum(e > 3 for e in i["ev"]); weak = stops < 2 and f[2] < ONE
        if weak: continue                                      # heard from one place only and not strongly: too often a bounce
        old = f[4] >= 1; person = z > ZCUT if z is not None else old; F.append(f[:4] + [round(1 + 10 * (z - ZCUT), 1) if z is not None else f[4]]); H.append(None if z is None else round(z, 2)); K.append("person" if person else "low"); I.append(dict(rate=i["rate"], ev=i["ev"], own=i["own"], old=f[4], **{"from": i.get("from")}))
    return dict({k: v for k, v in r.items() if k not in ("found", "info", "own")}, found=F, height_m=H, kind=K, info=I, own=r.get("own"))


if __name__ == "__main__":
    with open(sys.argv[2], "w") as fh:
        for l in open(sys.argv[1]): fh.write(json.dumps(decide(json.loads(l))) + "\n")
