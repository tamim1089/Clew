"""Write app/villas/list.json: the test villas (G48 to G60, G111 to G120) from best to worst inner wall shown, then the practice villas. Usage: python tools/villa_list.py [first villa to open]"""
import json, glob, os, sys
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app", "villas"); R = []
for f in glob.glob(os.path.join(D, "G*.json")):
    d = json.load(open(f))
    if "wall_score" not in d.get("floors", [{}])[0]: continue                                       # written by an older version of the exporter
    s = d["floors"][0]["wall_score"]; R.append((d["villa"], s[0] / max(s[1], 1e-9), d.get("set") != "test"))
R.sort(key=lambda r: (r[2], -r[1])); L = [r[0] for r in R]
if len(sys.argv) > 1 and sys.argv[1] in L: L.remove(sys.argv[1]); L.insert(0, sys.argv[1])
json.dump(L, open(os.path.join(D, "list.json"), "w")); print([(v, round(q, 2)) for v, q, _ in R])
