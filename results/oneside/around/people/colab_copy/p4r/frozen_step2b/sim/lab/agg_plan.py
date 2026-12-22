"""Table from house_plan.py lines. Usage: python agg_plan.py <file>"""
import sys, json, numpy as np
R = [json.loads(l) for l in open(sys.argv[1]) if l.startswith("{")]; print(len(R), "villas (simulated)")
for k, n in (("street", "facing the street, street scan alone"), ("x", "facing the street, all sides"), ("y", "running away from the street")):
    q = np.array([r["R"][k] for r in R if r["R"][k][1] > 0]); s = q[:, 0] / q[:, 1]; print(f"{n:38s} mean shown {s.mean():.3f}  pooled {q[:,0].sum():.0f} of {q[:,1].sum():.0f} m  false {q[:,2].sum()/max(1,q[:,3].sum()):.3f}  luck {np.mean(q[:,4]/q[:,1]):.3f}  empty villas {(q[:,3]==0).sum()}")
a = np.array([[sum(r["R"][k][i] for k in ("x", "y")) for i in range(4)] for r in R]); s = a[:, 0] / a[:, 1]; o = np.argsort(s); print("all inner walls: mean", s.mean().round(3), "false", (a[:, 2].sum() / a[:, 3].sum()).round(3), "| worst", R[o[0]]["villa"], s[o[0]].round(2), "middle", R[o[len(o) // 2]]["villa"], s[o[len(o) // 2]].round(2), "best", R[o[-1]]["villa"], s[o[-1]].round(2))
