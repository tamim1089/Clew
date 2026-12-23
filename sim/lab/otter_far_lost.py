"""G502 from 20 m, Crane's frozen rule C on the stored west and front pole files. Simulated. G502 is the house the rule was tuned on.
Per ground floor wall: share of lanes with echo over -32 dB, share with a drawn line within 0.20 m. Then: wrong lines that sit at a real wall's depth but past its end."""
import sys, os; sys.path[:0] = ["sim", "sim/lab"]
os.environ.update(HARD="1", VILLA="G502", SIDE="west")
import numpy as np, crane_far_c as F
for side in ("west", "front"):
    q = F.load(f"results/neon/raw_hollow_G502_{side}_far20_pole.npz"); M = F.lines(q, "C"); u, v, A = q["u"], q["v"], q["Az"]
    print(f"{side}: face echo comes {float(q['g']):.2f} m garden depth, zero shift {F.S.face_delay(f'results/neon/raw_hollow_G502_{side}_far20_pole.npz'):.2f} m")
    for w in F.S.walls_of("G502", side):
        lanes = [k for k, x in enumerate(u) if w["a"] < x < w["b"] and not F.C.near(np.array([x]), w["doors"], 0)[0]]
        if not lanes: continue
        loud = np.mean([np.max(A[k][np.abs(v - w["at"] - .15) <= .12]) > -32 for k in lanes])
        drawn = np.mean([any(j == k and abs(p - w["at"]) <= .2 for j, p in M) for k in lanes])
        print(f"  {w['name']:12s} {len(lanes) * .1:.1f} m: over -32 dB {loud:.0%}, drawn {drawn:.0%}")
    P = F.places(q); wrong = [(k, p) for k, p in M if not any(abs(z - p) <= .3 for z in P[k])]
    past = [(k, p) for k, p in wrong if any(abs(w["at"] - p) <= .3 and not w["a"] < u[k] < w["b"] and min(abs(u[k] - w["a"]), abs(u[k] - w["b"])) <= 1.5 for w in q["W"])]
    print(f"  drawn {len(M) * .1:.1f} m, wrong {len(wrong) * .1:.1f} m, of that within 1.5 m past a real wall end at its depth: {len(past) * .1:.1f} m", flush=True)
