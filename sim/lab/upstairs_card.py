"""Hawk (upstairs): the two-unit timeline, what is known after each step, mean of G501 to G505. CALCULATED (upstairs_moves.py, upstairs_found.py)."""
import numpy as np
S = "/tmp/claude-1000/s/314614984985/scratchpad/moves"
NAMES = [f"G50{i}" for i in range(1, 6)]
M = [dict(np.load(f"{S}/{n}.npz")) for n in NAMES]
F = [dict(np.load(f"{S}/found_{n}.npz")) for n in NAMES]


def walls(passes):
    return np.mean([np.any([v[f"w_{s}_{h}"] for s, h in passes], axis=0).mean() if passes else 0 for v in M])


def doors(passes):
    return np.mean([len(set().union(*[set(v[f"d_{s}_{h}"]) for s, h in passes])) / int(v["ndoor"]) if passes else 0 for v in M])


def found(stations, post):
    """stations: (side, position 0/1/2, height, minutes). Wolf's rule: summed echo >= 82; 25 mW."""
    out = []
    for v in F:
        ratio = 0
        for floor in (0, 1):
            r = sum(v[f"{s}|{k}|{h}|{floor}|{post}"][0] * t for s, k, h, t in stations) / 64 * 10 ** 4.6 if stations else np.zeros(v[f"front|0|2.8|{floor}|{post}"].shape[1])
            ratio = r if floor == 0 else np.concatenate([ratio, r])
        out.append((v[f"S_{post}"][:, None] * ratio[None] >= 82).mean())
    return float(np.mean(out))


def run(tag, st_h, steps):
    passes, stations, t = [], [], 0.0
    print(f"\n== {tag}")
    for label, mins, p, s in steps:
        passes += p; stations += [(a, k, st_h, mins) for a, k in s]; t += mins
        print(f"{t:5.1f} min | {label:44s} | walls {walls(passes):.2f} doors {doors(passes):.2f} | standing {found(stations, 'standing'):.2f} sitting {found(stations, 'sitting'):.2f} lying {found(stations, 'lying'):.2f}")
    return passes, stations


W1, W2 = 1.1, 0.95      # front/back walk 20 m, west/east 16 m at 0.3 m/s
def pairs(u1, u2):      # U1 and U2 start on neighbouring sides (front, west) and both move one side on (east, back)
    return [(u1, 2.8), (u2, 2.8)], [(u1, 4.2), (u2, 4.2)], [(u1, 1.3), (u2, 1.3)], [(u1, 6.1), (u2, 6.1)]


a, b = pairs("front", "west"), pairs("east", "back")
steps = [
    ("stop: front mid + west mid, 60 s", 1.0, [], [("front", 1), ("west", 1)]),
    ("walk front + west at 2.8 m", W1, a[0], []),
    ("walk back the same way at 4.2 m", W1, a[1], []),
    ("both move one side on: east + back", 0.6, [], []),
    ("stop: east mid + back mid, 60 s", 1.0, [], [("east", 1), ("back", 1)]),
    ("walk east + back at 2.8 m", W1, b[0], []),
    ("walk back at 4.2 m", W1, b[1], []),
    ("stop: east 1/6 + back 1/6", 1.0, [], [("east", 0), ("back", 0)]),
    ("stop: east 5/6 + back 5/6", 1.0, [], [("east", 2), ("back", 2)]),
    ("walk east + back at 1.3 m (doors)", W1, b[2], []),
    ("move back: front + west", 0.6, [], []),
    ("walk front + west at 1.3 m (doors)", W1, a[2], []),
    ("stop: front 1/6 + west 1/6", 1.0, [], [("front", 0), ("west", 0)]),
    ("stop: front 5/6 + west 5/6", 1.0, [], [("front", 2), ("west", 2)]),
    ("walk front + west at 6.1 m (drone)", W1, a[3], []),
    ("walk east + back at 6.1 m (drone)", W1, b[3], []),
]
passes, st = run("drones: stops at 9 m", 9.0, steps)
run("drones: stops at 6.5 m, at the roof beam (a straight-back echo to steady by)", 6.5, steps)
mast = [s for s in steps if "6.1" not in s[0]]
run("men: stops with the antenna on a 5 m mast", 5.0, mast)
run("men: stops at pole height 2.8 m, no mast", 2.8, mast)
allst = [(s, k, 9.0, 1.0) for s in ("front", "back", "west", "east") for k in range(3)]
for n in (1, 2, 4):
    print(f"all 12 places at 9 m, {n} min each: standing {found([(a, k, h, n) for a, k, h, _ in allst], 'standing'):.2f} sitting {found([(a, k, h, n) for a, k, h, _ in allst], 'sitting'):.2f} lying {found([(a, k, h, n) for a, k, h, _ in allst], 'lying'):.2f}")
opp = [("front", 1, 9.0, 8), ("back", 1, 9.0, 8)]; nei = [("front", 1, 9.0, 8), ("west", 1, 9.0, 8)]
print("8 min each, one place: opposite", [round(found(opp, p), 2) for p in ("standing", "sitting", "lying")], "neighbouring", [round(found(nei, p), 2) for p in ("standing", "sitting", "lying")])
