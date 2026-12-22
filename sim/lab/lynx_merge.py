"""Join two wall lines heard from opposite sides into one (lynx). Set on G502 and G503 (simulated), then frozen.
Opposite sides only (west/east, front/back): standing less than APART from each other and overlapping or less than GAP apart end to end.
The joined line stands in the middle and covers both. APART is the coordinator's number, GAP mine; neither was searched for."""
APART, GAP = .35, .3


def join(lines):
    """lines: (side, at, a, b), all running the same way. Returns the same shape; a joined line has side 'both'."""
    groups = [dict(side={s}, lo=at, hi=at, a=a, b=b) for s, at, a, b in sorted(lines, key=lambda q: (q[1], q[2]))]
    while True:
        best = None
        for i, p in enumerate(groups):
            for j in range(i + 1, len(groups)):
                q = groups[j]
                spread = max(p["hi"], q["hi"]) - min(p["lo"], q["lo"])
                if len(p["side"] | q["side"]) < 2 or spread >= APART or max(p["a"], q["a"]) - min(p["b"], q["b"]) > GAP: continue
                if best is None or spread < best[0]: best = (spread, i, j)
        if best is None: break
        _, i, j = best; q = groups.pop(j); p = groups[i]
        p.update(side=p["side"] | q["side"], lo=min(p["lo"], q["lo"]), hi=max(p["hi"], q["hi"]), a=min(p["a"], q["a"]), b=max(p["b"], q["b"]))
    return [("both" if len(g["side"]) > 1 else next(iter(g["side"])), round((g["lo"] + g["hi"]) / 2, 2), g["a"], g["b"]) for g in groups]
