import sys; sys.path[:0]=["sim","sim/lab"]
import numpy as np, crane_far_c as C
for s in ("west","front"):
    q=C.load(f"results/neon/raw_hollow_G502_{s}_far20_pole_aim.npz"); v=q["v"]; A=q["Az"]; P=C.places(q); g=q["gap"]
    band=np.abs(v-g)<=.15
    empty=[A[k,band].max() for k,m in enumerate(P) if not any(abs(z-g)<=.3 for z in m)]
    print(s,"garden depth",round(g,2),"m | lanes with no wall there",len(empty),"median",round(float(np.median(empty)),1),"dB, over -32 dB:",round(float(np.mean(np.array(empty)>-32)),2), "over -34:",round(float(np.mean(np.array(empty)>-34)),2))
