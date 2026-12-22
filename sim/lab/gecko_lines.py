"""Control check for ticks P4.10.6 and P4.10.7: lines with no radar, scored by the P1 wall scorer. Simulated G502 plan. Run from the repo root through slot.sh."""
import sys; sys.path[:0]=["sim","sim/lab"]
import numpy as np, crane_controls as C
W=C.plan("G502"); u,v=C.u,C.v
print("inner y walls, m from west:",sorted({round(w["at"],2) for w in W if w["axis"]=="y"}))
def line(d):
    on=np.zeros((len(u),len(v)),bool); on[:,np.argmin(np.abs(v-d))]=True
    h,dr,wr,tot=C.count(on,W); return round(h/tot,2), round(wr/dr,2)
for name,ds in {"raw mirror 2.49 and 12.92 (the row)":[2.49,12.92],"as the scorer draws them 13.21":[13.21],"east 6.23 -> 8.77":[8.77],"13.21 + 8.77":[13.21,8.77]}.items():
    on=np.zeros((len(u),len(v)),bool)
    for d in ds: on[:,np.argmin(np.abs(v-d))]=True
    h,dr,wr,tot=C.count(on,W); print(name,"shown",round(h/tot,2),"wrong",round(wr/dr,2))
r=[]
for off in np.arange(0,2.5,0.1):
    on=np.zeros((len(u),len(v)),bool)
    for d in np.arange(0.7+off,14.3,2.5): on[:,np.argmin(np.abs(v-d))]=True
    h,dr,wr,tot=C.count(on,W); r.append((round(h/tot,2),round(float(off),1),round(wr/dr,2)))
print("lines every 2.5 m, all start points: min",min(r),"max",max(r))
