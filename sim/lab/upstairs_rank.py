"""Hawk (upstairs): rank the moves of sim/lab/upstairs_moves.py by gain per minute, mean over G501 to G505. CALCULATED from plans.
Walls: share of inner wall metres (both floors) seen face-on with no other inner wall in front. People: share of floor where a still person
can be picked up with 25 mW (15 dB over noise, 120 s); rooms: share of rooms where half the floor or more can."""
import numpy as np, sys
S = "/tmp/claude-1000/s/314614984985/scratchpad/moves"
V = [dict(np.load(f"{S}/G50{i}.npz", allow_pickle=False)) for i in range(1, 6)]
SIDES, WH, PH, V_WALK = ("front", "back", "west", "east"), (1.3, 2.8, 4.2, 6.1), (2.8, 5.0, 7.0, 9.0), 0.3


def minutes(side, v):
    return ((15.0 if side in ("front", "back") else float(v["D"])) + 5.0) / V_WALK / 60


def walls_share(chosen):
    return np.array([np.any([v[f"w_{s}_{h}"] for s, h in chosen], axis=0).mean() if chosen else 0.0 for v in V])


def doors_share(chosen):
    return np.array([len(set().union(*[set(v[f"d_{s}_{h}"]) for s, h in chosen])) / int(v["ndoor"]) if chosen else 0.0 for v in V])


def people(chosen, posture):
    floor_share, room_share, up, down = [], [], [], []
    for v in V:
        got, rooms = [], []
        for f in (0, 1):
            m = np.zeros(len(v[f"rid_{f}"]), bool)
            for s, k, h in chosen:
                m |= v[f"p_{s}_{k}_{h}_{f}_{posture}"]
            got.append(m); rooms += [m[v[f"rid_{f}"] == r].mean() >= 0.5 for r in np.unique(v[f"rid_{f}"])]
        floor_share.append(np.concatenate(got).mean()); room_share.append(np.mean(rooms)); down.append(got[0].mean()); up.append(got[1].mean())
    return np.mean(floor_share), np.mean(room_share), np.mean(down), np.mean(up)


def beds(chosen):
    out = []
    for v in V:
        hit = []
        for f in (0, 1):
            n = int(v[f"nbed_{f}"])
            m = np.zeros(n, bool)
            for s, k, h in chosen:
                if n:
                    m |= v[f"b_{s}_{k}_{h}_{f}"]
            hit += list(m)
        out.append(np.mean(hit))
    return np.mean(out)


print("== walls: greedy order, gain per walking minute (mean of five villas)")
todo = [(s, h) for s in SIDES for h in WH]; chosen, t = [], 0.0
while todo:
    base_w, base_d = walls_share(chosen).mean(), doors_share(chosen).mean()
    def value(m):
        mins = np.mean([minutes(m[0], v) for v in V])
        return ((walls_share(chosen + [m]).mean() - base_w) + 0.3 * (doors_share(chosen + [m]).mean() - base_d)) / mins, mins
    best = max(todo, key=lambda m: value(m)[0]); (g, mins) = value(best)
    if g <= 0.005:
        break
    chosen.append(best); todo.remove(best); t += mins
    ws, ds = walls_share(chosen), doors_share(chosen)
    print(f"{len(chosen):2d}. {best[0]:5s} {best[1]} m  +{mins:.1f} min (walk total {t:4.1f})  walls {ws.mean():.2f} (worst villa {ws.min():.2f})  doors {ds.mean():.2f}")
allm = [(s, h) for s in SIDES for h in WH]
print(f"ceiling, every side and height: walls {walls_share(allm).mean():.2f} (villas {np.round(walls_share(allm), 2)}), doors {doors_share(allm).mean():.2f}")
for name, sel in (("pole 2.8 m only, four sides", [(s, 2.8) for s in SIDES]), ("plus 4.2 m", [(s, h) for s in SIDES for h in (2.8, 4.2)]), ("one side only, both heights", [("front", 2.8), ("front", 4.2)]),
                  ("front+west", [(s, h) for s in ("front", "west") for h in (2.8, 4.2)]), ("front+back", [(s, h) for s in ("front", "back") for h in (2.8, 4.2)])):
    print(f"  {name:28s} walls {walls_share(sel).mean():.2f}  doors {doors_share(sel).mean():.2f}")

print("\n== people: greedy station order, 60 s each, sitting person (mean of five villas): share of floor, of rooms, ground, upstairs")
todo = [(s, k, h) for s in SIDES for k in range(3) for h in PH]; chosen = []
for n in range(1, 17):
    best = max(todo, key=lambda m: people(chosen + [m], "sitting")[0] + 0.3 * people(chosen + [m], "lying")[0])
    chosen.append(best); todo.remove(best)
    a = people(chosen, "standing"); b = people(chosen, "sitting"); c = people(chosen, "lying")
    print(f"{n:2d}. {best[0]:5s} at {('1/6', '1/2', '5/6')[best[1]]} of the side, {best[2]} m | standing {a[0]:.2f} rooms {a[1]:.2f} | sitting {b[0]:.2f} rooms {b[1]:.2f} (ground {b[2]:.2f} up {b[3]:.2f}) | lying {c[0]:.2f} rooms {c[1]:.2f} | beds {beds(chosen):.2f}")
allp = [(s, k, h) for s in SIDES for k in range(3) for h in PH]
for p in ("standing", "sitting", "lying"):
    print(f"ceiling {p:8s} floor {people(allp, p)[0]:.2f} rooms {people(allp, p)[1]:.2f}", end=" | ")
    for h in PH:
        sel = [(s, k, h) for s in SIDES for k in range(3)]
        print(f"all stations at {h} m: {people(sel, p)[0]:.2f}", end="; ")
    print()
for name, sides in (("front only", ("front",)), ("front+back", ("front", "back")), ("front+west", ("front", "west")), ("all four", SIDES)):
    for hs, tag in (((2.8,), "pole 2.8"), ((2.8, 7.0), "2.8+7.0")):
        sel = [(s, k, h) for s in sides for k in range(3) for h in hs]
        print(f"  {name:11s} {tag:8s} standing {people(sel, 'standing')[0]:.2f}  sitting {people(sel, 'sitting')[0]:.2f}  lying {people(sel, 'lying')[0]:.2f}  beds {beds(sel):.2f}")
