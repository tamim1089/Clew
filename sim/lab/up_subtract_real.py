import os,sys; os.environ.update(VILLA="G501",HARD="1"); sys.path[:0]=["sim","sim/lab"]
import numpy as np, villa as V
from up_subtract import *; from up_subtract_test import match; from scan_small import wide
W,Dp=15.,V.OUT["depth"]
def run(side,rows,order,win=0):
    q=np.load(f"results/oneside/around/profile/G501_{side}.npz"); A,x=wide(q["S"],q["x"]); d,f,a=q["d"],q["f"]*1e9,float(q["dist"]); F=tones(f); g=np.abs(d)<.3; S=A[rows].astype(complex); T=spec(S[:,:,g],d[g],F); nb=V.OUT['neighbours'][side]; n=V.OUT["neighbours"][side]["d"]; Y=S
    for D,o in((n-a,2),(n,3),(2*n-a,4)):
        if D<d[-1]-.5: Y=Y-(subtract_free(Y,x,d,f,D,use=(x>nb['a']+.3)&(x<nb['b']-.3)) if order==9 else subtract(Y,x,d,f,D,1 if order==1 else [1,o],win,(0,)))
    return S,Y,x,d,F,T
hi,lo=slice(3,6),slice(0,3)
for side,name,e0,wx,ox in(("east","street1",4.70,(.6,1.8),(6,10)),("east","hallend",7.77,(7,9),(1,5.5)),("back","hall2",6.01,(8,11.6),(3.5,6.5)),("back","hall1",7.28,(8,11.6),None)):
    e=np.arange(e0-.3,e0+.42,.03); print(f"\n{side} {name}, read at {e0} m\n  depth                ",*(f"{v:5.2f}" for v in e))
    for lab,rows,o,w in(("low",lo,9,0),("high",hi,1,0),("high",hi,9,0)):
        S,Y,x,d,F,T=run(side,rows,o,w); k=np.abs(d-e.mean())<.7
        for t,Z in((("before",S),) if rows==lo or o==1 else ())+(("after",Y),):
            m=match(Z[:,:,k],x,d[k],F,T,e)
            for p,r in(("wall",wx),("none",ox)):
                if r: print(f"  {lab:4s} {t:6s} {p} o{o} w{w}  ",*(f"{v:5.0f}" for v in np.median(m[(x>r[0])&(x<r[1])],0)))
