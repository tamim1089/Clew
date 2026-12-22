"""How many metres of inner wall are the first wall in line from at least one of the four sides, and how many stand behind one or two other inner walls? Counted from the floor plan, straight through, door openings let you pass. No radar in it. Usage: VILLA=G501 HARD=1 python sim/lab/firstline.py"""
import os, sys; sys.path[:0]=["sim","sim/lab"]
import numpy as np, villa as V
D,W=V.OUT["depth"],15.0
G=[w for w in V.WALLS if w["z"][0]<.1 and w.get("grp")=="in"]
tot=0; n={0:0,1:0,2:0,3:0}; one=0
for w in G:
    for q in np.arange(w["a"]+.025,w["b"],.05):
        if any(lo<=q<=hi for d in w["doors"] for lo,hi in [d[:2]]): continue
        tot+=.05; c=[]
        for sgn in (-1,1):          # walls between this place and the outer wall on either side, straight through
            c.append(sum(1 for o in G if o is not w and o["axis"]==w["axis"] and o["a"]<=q<=o["b"] and (o["at"]-w["at"])*sgn>0.02 and not any(lo<=q<=hi for d in o["doors"] for lo,hi in [d[:2]])))
        n[min(min(c),3)]+=.05
print(os.environ["VILLA"], f"inner walls downstairs {tot:.1f} m; walls in front from the better side:", {k:round(v,1) for k,v in n.items()}, f"share first in line {n[0]/tot:.2f}, at most one in front {(n[0]+n[1])/tot:.2f}")
