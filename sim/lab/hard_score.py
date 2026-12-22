"""Score one hard villa per antenna mount (rules in docs/research/one-side/hard20_2026-12-16.md).
Usage: VILLA=G7 HARD=1 python sim/lab/hard_score.py <dots.bin> <out.json>"""
import sys, json, os
import numpy as np, villas20_score as S
UP = ((4.5, 5.1), 4.8, (3.5, 7.0)); GR = (0.0, 3.5)
MOUNTS = {"pole_3.0_3.4": ((2.95, 3.49), 3.2, GR), "pole_2.6_2.85": ((2.55, 2.9), 2.72, GR), "chest_1.1_1.5": ((1.0, 1.6), 1.3, GR), "all_ground_rows": ((1.0, 3.49), 3.2, GR)}


def score_all(D):
    r = {k: S.score(D, {"ground": v}) for k, v in MOUNTS.items()}; r["first_floor_4.6_5.0"] = S.score(D, {"first": UP})
    return r


if __name__ == "__main__":
    r = score_all(np.fromfile(sys.argv[1], np.float32).reshape(-1, 5)); r["villa"] = os.environ["VILLA"]; r["info"] = S.V.HARD_INFO
    json.dump(r, open(sys.argv[2], "w"), indent=1)
