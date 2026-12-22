import sys; sys.argv=["x","n","G501"]; exec(open("sim/lab/people_v4_echoscore.py").read().split('for tag in ("own"')[0])
X=[]
for villa in ("G501","G502"):
    for r in load("own"):
        k,w=sort(r)
        for x,p in enumerate(r["post"]): o=np.array(r["own"][x]); X.append((p,o.sum(),np.sort(o)[-1],x in w.values(),villa,r["floor"],tuple(r["people"][x])))
print("found by summed echo, all postures:"); s=np.array([x[1] for x in X]); f=np.array([x[3] for x in X])
for a,b in ((0,10),(10,20),(20,40),(40,80),(80,160),(160,1e12)): k=(s>=a)&(s<b); print(f"  {a:4.0f} to {b:.0f}: {f[k].sum()}/{k.sum()}")
edges=np.array([0,10,20,40,80,160,1e15]); rate=np.array([f[(s>=a)&(s<b)].mean() for a,b in zip(edges[:-1],edges[1:])])
P=lambda v: rate[np.clip(np.searchsorted(edges,v,side="right")-1,0,5)]
for p in ("sitting","lying","standing"):
    v=np.array([x[1] for x in X if x[0]==p]); print(p,"summed echo 10/50/90 %",np.quantile(v,[.1,.5,.9]).round(1),"| expected share found at +0 5 10 15 20 25 30 dB:",[round(float(P(v*10**(d/10)).mean()),2) for d in (0,5,10,15,20,25,30)])
for fl in (("G501",0),("G501",1),("G502",0),("G502",1)):
    print(fl,{p:[round(float(P(np.array([x[1] for x in X if x[0]==p and x[4:6]==fl])*10**(d/10)).mean()),2) for d in (0,10,20)] for p in ("sitting","lying")})
