cd /content/clew; date; ps -eo pid,etimes,args | grep -E "people_v[34]|people_trace" | grep -v grep; nvidia-smi --query-gpu=memory.used,memory.total,utilization.gpu --format=csv,noheader; mkdir -p /content/p4; ls -la /content/p4
mkdir -p /content/p4/old_edges; find /content/p4 -maxdepth 1 -name "*.npz" -exec mv {} /content/p4/old_edges/ \;; ls sim/edge_fix.py; grep -c edge_fix sim/walk.py
while pgrep -f "lab/people_v[34]_paths.py" >/dev/null; do sleep 5; done
export HARD=1 NOPEOPLE=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 PYTHONPATH=sim:sim/lab OMP_NUM_THREADS=2
ONE=1 VILLA=G501 FLOOR=0 python3 -W ignore sim/lab/people_v4_paths.py; python3 - <<'X'
import numpy as np
Z=np.load("/content/p4/smoke.npz"); I=Z["I"]; n=len(Z["P"]); print("spots",n)
for k,s in enumerate(Z["stops"]):
    m=I[:,0]==k; e=np.zeros((2*n,16)); np.add.at(e,(I[m,2],I[m,1]),np.abs(Z["a"][m])**2); d=10*np.log10(np.maximum(e.mean(1),1e-30)); print("side",("front","back","west","east")[int(s[0])],round(float(s[1]),1),"paths",int(m.sum()),"links without a path",int((e==0).sum()),"of",e.size,"one-way dB chest weakest/middle/best",np.quantile(d[:n],[0,.5,1]).round(1))
X
date
