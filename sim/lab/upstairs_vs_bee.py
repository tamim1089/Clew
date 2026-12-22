"""Hawk (upstairs): my walls-in-view count split by floor, to set beside Bee's (bee_positions_loss.py). CALCULATED.
In view = first wall on the line (no inner wall in front), and no window, beam, column, slab or metal in the way; a door
opening counts as not seen. Level looks: ground walls from 2.8 m, upstairs walls from 4.2 m. Mean of G501 to G505.
  tools/slot.sh .venv/bin/python sim/lab/upstairs_vs_bee.py"""
import sys
import numpy as np
sys.path[:0] = ["sim", "sim/lab"]
import upstairs_moves as M

SETS = {"street only": ["front"], "street + one side (west)": ["front", "west"], "all four sides": ["front", "west", "back", "east"]}


def main():
    got = {}
    for name in [f"G50{i}" for i in range(1, 6)]:
        H = M.House(name)
        cls = {(s, f): M.wall_view(H, f, s, 2.8 if f == 0 else 4.2)[0] for s in SETS["all four sides"] for f in (0, 1)}
        for label, sides in SETS.items():
            seen = [np.any([cls[(s, f)] == 0 for s in sides], axis=0) for f in (0, 1)]
            got.setdefault(label, []).append((seen[0].mean(), seen[1].mean(), np.concatenate(seen).mean()))
        best = max(("west", "east"), key=lambda s: np.any([cls[("front", 0)] == 0, cls[(s, 0)] == 0], axis=0).mean())
        got.setdefault("street + best side", []).append(tuple(
            np.concatenate([np.any([cls[("front", f)] == 0, cls[(best, f)] == 0], axis=0) for f in fs]).mean() for fs in ((0,), (1,), (0, 1))))
    for label, rows in got.items():
        a = np.array(rows)
        print(f"{label:26s} | " + " | ".join(f"{t} {a[:, i].mean():.0%} ({a[:, i].min():.0%} to {a[:, i].max():.0%})" for i, t in enumerate(("ground", "upstairs", "both floors"))))


if __name__ == "__main__":
    main()
