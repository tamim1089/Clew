"""Same seeds, same answer? Compares two files of people_v4_sum.py draw by draw."""
import json, sys
a, b = [{json.loads(l)["draw"]: json.loads(l) for l in open(f)} for f in sys.argv[1:3]]
for k in sorted(set(a) & set(b)):
    x, y = a[k], b[k]; n = max(abs(p[j] - q[j]) for p, q in zip(x["found"], y["found"]) for j in range(3)) if x["found"] and y["found"] else 0; print("draw", k, "marks", len(x["found"]), len(y["found"]), "largest difference in place or evidence", round(n, 3), "echo of the bodies the same:", x["own"] == y["own"])
