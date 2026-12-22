"""Two walks at different distances from the house (y = -3.0 and -3.4 m). A wall inside the house keeps its place on the
map. An echo from behind the walker moves by twice the change (0.8 m), and echoes off edges and repeats move too. So a dot
stays only if the other walk has a dot within DY in depth and one step in x, at the same antenna height.
Usage: VILLA=A HARD=1 python sim/lab/two_walks.py <dots walk 1> <dots walk 2> <out.json>   or: selftest"""
import sys, json, os
import numpy as np
DY, DX = 0.06, 0.075                                # depth: the tolerance vertical_check already uses; x: one 0.05 m step


def keep(a, b):
    return np.array([bool(np.any((np.abs(b[:, 2] - p[2]) < 0.02) & (np.abs(b[:, 0] - p[0]) < DX) & (np.abs(b[:, 1] - p[1]) <= DY))) for p in a], bool)


if __name__ == "__main__":
    if sys.argv[1] == "selftest":
        x = np.arange(0, 5, .05); wall = np.array([(q, 5.0, 3.2, 1, 0) for q in x]); b1 = np.array([(q, 8.0, 3.2, 1, 0) for q in x]); b2 = b1 - [0, .8, 0, 0, 0]
        k = keep(np.vstack([wall, b1]), np.vstack([wall + [0, .02, 0, 0, 0], b2])); assert k[:len(x)].all() and not k[len(x):].any(); print("two_walks selftest ok")
        sys.exit()
    import hard_score as H
    L = lambda p: np.fromfile(p, np.float32).reshape(-1, 5)
    a, b = L(sys.argv[1]), L(sys.argv[2]); both = np.vstack([a[keep(a, b)], b[keep(b, a)]])
    r = {n: H.score_all(d) for n, d in (("walk 1", a), ("walk 2", b), ("both walks agree", both))}
    json.dump(r, open(sys.argv[3], "w"), indent=1)
    for n, q in r.items():
        for k, v in q.items():
            print(f"{os.environ.get('VILLA')} {n:17s} {k:20s} inner {v['inner_shown']:.2f} back {v['back_shown']:.2f} ghosts {v['ghost']:.2f} false walls {v['false_walls']} dots {v['dots_inside']}")
