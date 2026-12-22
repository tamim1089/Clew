"""Applies docs/debate/agents/proof/q8_before.md (written before G503/G504 were scanned) to Crane's frozen limit.
Crane's scoring is imported unchanged. Simulated. The truth only sorts a failure; the sweep is never a score.
  python sim/lab/proof_q8_verdict.py G502            reference house first
  python sim/lab/proof_q8_verdict.py G503            then each new one (or G503 west.npz east.npz for the 8M-ray rerun)
  python sim/lab/proof_q8_verdict.py verdict         sorts what has been run"""
import hashlib, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "docs/debate/agents/proof")
FROZEN = {"crane_factory.py": "96e000a9690e75ec", "neon_hood_test.py": "f5856549e37e8a0b"}
SWEEP = [float(t) for t in np.arange(-60.0, -4.9, 0.5)]
passes = lambda r: r[0] >= 0.50 and r[1] <= 0.30          # Crane's line: shown, wrong


def changed():
    return [n for n, h in FROZEN.items() if not hashlib.sha256(open(os.path.join(HERE, n), "rb").read()).hexdigest().startswith(h)]


def first_only(walls):
    """Same walls, with every stretch that has another wall in front from both sides cut out, to see the first walls alone."""
    Y = [w for w in walls if w["axis"] == "y"]
    covers = lambda w, p: w["a"] < p < w["b"] and not any(a <= p <= b for a, b in w["doors"])
    out = []
    for w in walls:
        hid = [] if w["axis"] != "y" else [(p - .05, p + .05) for p in np.arange(.5, 30, .1)
               if min(sum(covers(o, p) and o["at"] < w["at"] - .3 for o in Y), sum(covers(o, p) and o["at"] > w["at"] + .3 for o in Y)) >= 1]
        out.append(dict(w, doors=list(w["doors"]) + hid))
    return out


def run(house, files):
    import crane_factory as F
    u, v, A, walls = F.load(house, files)
    moved = [dict(w, at=w["at"] + 2.5) for w in walls]
    at = lambda T, W: [round(float(q), 3) for q in F.score(u, v, A, W, T, u > -1)]
    res = dict(files=files, frozen=at(F.LIMIT, walls), moved=at(F.LIMIT, moved), first=at(F.LIMIT, first_only(walls))[0], sweep={str(T): at(T, walls) for T in SWEEP})
    json.dump(res, open(os.path.join(OUT, f"q8_{house}.json"), "w"))
    good = [T for T in SWEEP if passes(res["sweep"][str(T)])]
    print(f"{house}: at {F.LIMIT} dB shown {res['frozen'][0]:.2f} wrong {res['frozen'][1]:.2f} ({res['frozen'][2]:.1f} m drawn), "
          f"walls moved 2.5 m shown {res['moved'][0]:.2f} | first walls alone shown {res['first']:.2f} | limits that pass: " + (f"{good[0]} to {good[-1]} dB ({len(good) * .5:.1f} dB)" if good else "none"))


def verdict():
    have = {h: json.load(open(p)) for h in ("G502", "G503", "G504") if os.path.exists(p := os.path.join(OUT, f"q8_{h}.json"))}
    bad = changed()
    ref = have.get("G502")
    if bad or ref is None or abs(ref["frozen"][0] - 0.75) > 0.006 or abs(ref["frozen"][1] - 0.19) > 0.006:
        return print("VOID:", f"changed scripts {bad}" if bad else "G502 is missing or no longer gives 0.75 shown at 0.19 wrong")
    good = {h: {T for T in SWEEP if passes(r["sweep"][str(T)])} for h, r in have.items()}
    new = [h for h in ("G503", "G504") if h in have]
    if not new:
        return print("no new house has been run yet")
    failed = []
    for h in new:
        r = have[h]
        if passes(r["frozen"]):
            print(f"{h}: holds" if r["moved"][0] < 0.5 * r["frozen"][0] else f"{h}: DEAD, the picture (walls moved 2.5 m do as well)")
            continue
        failed.append(h)
        if not good[h]:
            print(f"{h}: DEAD, the picture: no limit passes (one rerun at 8,000,000 rays is allowed)")
        elif not good[h] & good["G502"]:
            print(f"{h}: DEAD, the one number: it passes at {min(good[h])} to {max(good[h])} dB, G502 never there")
        else:
            both = sorted(good[h] & good["G502"])
            print(f"{h}: only needs more practice houses: shared {both[0]} to {both[-1]} dB" + (" (fragile)" if len(both) * .5 < 3 else ""))
    if len(new) == 2 and failed and all(good[h] for h in new):
        joint = sorted(set.intersection(good["G502"], *(good[h] for h in new)))
        print(f"all three: shared {joint[0]} to {joint[-1]} dB, middle {float(np.median(joint))}" + (" (fragile)" if len(joint) * .5 < 3 else "")
              if joint else "all three: no shared limit, so DEAD, the one number")


if __name__ == "__main__":
    if sys.argv[1] == "verdict":
        verdict()
    else:
        h = sys.argv[1]
        files = sys.argv[2:4] or [f"results/neon/raw_hollow_{h}_{s}_d100_noext_fb40.npz" for s in ("west", "east")]
        missing = [f for f in files if not os.path.exists(f)]
        sys.exit(f"not here yet: {missing}") if missing else run(h, files)
