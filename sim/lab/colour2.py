"""Frequency shape (tilt) of walls, known false lines and empty floor, from the small copies of the raw scans (sim/lab/scan_small.py). Tilt = lower half of the band minus upper half, in dB, relative to the outer wall at the same place. Simulated. Usage: VILLA=G501 python sim/lab/colour2.py"""
import os, sys; os.environ.setdefault("VILLA","G501"); os.environ["HARD"]="1"; sys.path[:0]=["sim","sim/lab"]
import numpy as np, villa as V
from scan_small import wide
D,W=V.OUT["depth"],15.0; v=os.environ["VILLA"]; G=[w for w in V.WALLS if w["z"][0]<.1 and w.get("grp")=="in"]; R=[]
def walls(side):
    ax="y" if side in("west","east") else "x"; f=dict(west=lambda q:q,east=lambda q:W-q,back=lambda q:D-q,front=lambda q:q)[side]
    return [(f(w["at"]),w["a"],w["b"],[d[:2] for d in w["doors"]]) for w in G if w["axis"]==ax]
def copies(side):
    g,a=V.GAPS[side],V.DISTS[side]; K={"garden wall":[g-.17,2*g-.34,2*g-a-.34]}; n=V.OUT["neighbours"].get(side)
    if n: n=n["d"]; K["neighbour"]=[n-.17,n-a-.17,n-2*a-.17,n+g-.34,n+g-a-.34]
    return {k:[x for x in q if x>.6] for k,q in K.items()}
def auc(a,b): a,b=np.asarray(a),np.asarray(b); return float(np.mean([(a>q).mean()+.5*(a==q).mean() for q in b])) if len(a) and len(b) else np.nan
for side,n in (("west","west"),("east","east"),("back","back"),("front","boom")):
    f=f"results/oneside/around/profile/{v}_{n}.npz"
    if not os.path.exists(f): continue
    q=np.load(f); d,z=q["d"],q["z"]; S,x=wide(q["S"],q["x"]); T=walls(side); K=copies(side)
    for row,(lo,hi) in dict(low=(1.9,2.4),high=(2.5,3.3)).items():
        iz=(z[:,0]>=lo)&(z[:,1]<=hi); P=np.abs(S[iz])                                   # heights x places x depth x band
        A=np.sqrt((P**2).mean(0)); A=A/np.maximum(A[:,np.abs(d)<.2].max(1,keepdims=True),1e-15); db=20*np.log10(A+1e-9)          # per band relative to the outer wall there
        lv=db.mean(-1); tilt=db@np.array([1.5,.5,-.5,-1.5])/2.5                       # dB between band halves (slope fit, 1.6 GHz apart)
        for ix,xx in enumerate(x):
            if xx<.4 or xx>(W if side in("back","front") else D)-.4: continue
            here=[t for t in T if t[1]<=xx<=t[2] and not any(u<=xx<=w for u,w in t[3])]; near=lambda e,m=.35: any(abs(e-t[0]-.14)<m for t in here)
            def add(kind,e):
                k=np.flatnonzero(np.abs(d-e)<.15); k=k[(k>0)&(k<len(d)-1)]
                if len(k)==0: return
                j=k[lv[ix,k].argmax()]; R.append((side,row,kind,xx,e,tilt[ix,j],lv[ix,j], lv[ix,j]>=max(lv[ix,j-1],lv[ix,j+1])))
            for t in here: add(f"wall, {min(2,sum(u[0]<t[0]-.02 for u in here))} in front",t[0]+.14)
            for c,E in K.items():
                for e in E:
                    if e<d[-1]-.2 and not near(e): add("copy, "+c,e)
            for e in np.random.default_rng(ix).uniform(1,min(10,d[-1]-.3),5):
                if not near(e,.4) and not any(abs(e-c)<.35 for E in K.values() for c in E): add("empty",e)
for row in("low","high"):
    for loud in (-90,-65):
        print(f"{row} row, echoes louder than {loud} dB under the outer wall"); g={}
        for r in R:
            if r[1]==row and r[6]>loud: g.setdefault(r[2],[]).append(r)
        c=[r[5] for k in g if k.startswith("copy") for r in g[k]]
        for k in sorted(g): t=[r[5] for r in g[k]]; print(f"  {k:20s} {len(t):4d} places, tilt {np.median(t):5.1f} ({np.percentile(t,25):5.1f} to {np.percentile(t,75):5.1f}), level {np.median([r[6] for r in g[k]]):6.1f}"+(f", told from copies {auc(t,c):.2f}" if not k.startswith("copy") else ""))
    for side in("west","east","back","front"):
        a=[r[5] for r in R if r[0]==side and r[1]==row and r[2].startswith("wall") and r[6]>-90]; c=[r[5] for r in R if r[0]==side and r[1]==row and r[2].startswith("copy") and r[6]>-65]; print(f"  {side:6s} walls {np.median(a) if a else np.nan:5.1f} ({len(a)}), loud copies {np.median(c) if c else np.nan:5.1f} ({len(c)}), told apart {auc(a,c):.2f}")
