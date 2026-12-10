source ~/sounding-env/bin/activate
while pgrep -f "people2/go2.sh" > /dev/null; do sleep 5; done
python - > people2/run_all4_z4.5_rerun.log 2>&1 <<"PY"
import json, os, sys
sys.path.insert(0, "sim")
import people2 as P
fn = os.path.join(P.OUT, "people2.json")
r = P.score_config(4.5, "all4")
allres = json.load(open(fn)); allres["z4.5_all4"] = r
json.dump(allres, open(fn, "w"), indent=1)
print("merged", list(allres))
PY
python sim/people2.py detections > people2/detections.log 2>&1
python sim/people2.py check > people2/check_final.log 2>&1
echo done > people2/go3.done
