"""Before building a through-the-house scan: the most a straight street-to-back path could do about the wrong lines of the two-sides union (G501, G503). Uses the TRUE walls as a perfect counter, so it is a ceiling, not a reading. Calculated.
  python sim/lab/crane_through_ceiling.py"""
import sys, io, contextlib; sys.path[:0]=["sim","sim/lab"]
import numpy as np, crane_over as O
V,R=O.V,O.R
for h in ("G501","G503"):
    S=[(q,O.lines(q)) for q in (O.load(h,"front"),O.load(h,"back"))]; q=S[0][0]; u=q["u"]
    with contextlib.redirect_stdout(io.StringIO()): R.S.walls_of(h,"front")
    import villa as H
    W=[w for w in H.WALLS if w.get("grp")=="in" and w["axis"]=="x"]
    def cnt(x,z,half): return ({round(w["at"],2) for w in W for s0,s1,z0,z1 in H.wall_pieces(w) if s0-half<=x<=s1+half and z0<=z<=z1})
    All=R.places(q); pool=[]
    for qq,M in S:
        new=[]
        for k,p in M:
            near=[z for z in All[k] if abs(z-p)<=.3]; st=2 if any(not O.strip(qq,z) for z in near) else 1 if near else 0
            same=[e for e in pool if e[0]==k and abs(e[1]-p)<=.3]
            if same: same[0][2]=max(same[0][2],st)
            else: new.append([k,p,st])
        pool+=new
    wr=[e for e in pool if e[2]==0]; tr=[e for e in pool if e[2]==2]
    print(h,"lanes",len(u),f"wrong {len(wr)*.1:.1f} m true {len(tr)*.1:.1f} m")
    for name,zs,half in (("2.6 m only",(2.6,),0),("2.6+4.5",(2.6,4.5),0),("2.6+4.5 blur 1.2 m",(2.6,4.5),1.2),("1.2+4.5",(1.2,4.5),0)):
        k={i:len(set().union(*[cnt(u[i],z,half) for z in zs])) for i in range(len(u))}
        n={i:sum(e[0]==i and e[2]!=1 for e in pool) for i in k}
        nw={i:sum(e[0]==i for e in wr) for i in k}
        gone=sum(nw[i] for i in k if k[i]==0); over=sum(min(nw[i],max(0,n[i]-k[i])) for i in k)
        lost=sum(e[2]==2 and k[e[0]]==0 for e in pool)
        w2=len(wr)-over
        print(f"  {name:20s} lanes with no wall {np.mean([v==0 for v in k.values()]):.2f}; yes/no removes {gone/max(len(wr),1):.2f} of wrong (loses {lost/max(len(tr),1):.2f} of true); perfect count at most {over/max(len(wr),1):.2f} -> wrong share {w2/(w2+len(tr)):.2f}; yes/no wrong share {(len(wr)-gone)/(len(wr)-gone+len(tr)-lost):.2f}")
