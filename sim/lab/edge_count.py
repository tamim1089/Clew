"""Do the false lines of G502/G503 stop at window edges? Scans at home, simulated. PREDICTION written before the run: garden wall copies stand along the whole side at 2.0/2.3 m; at most 0.3 of the false metres lie on a run with an end within 0.4 m of a ground-floor window or door edge beyond chance."""
import os, sys; os.environ["HARD"]="1"; os.environ.setdefault("SIDE","back"); sys.path[:0]=["sim","sim/lab"]
import numpy as np, villa as V
v=os.environ["VILLA"]; D0=V.OUT["depth"]; P="results/oneside/around/profile/"; R=np.random.default_rng(1)
place=dict(west=lambda q:q,east=lambda q:15.-q,back=lambda q:D0-q,front=lambda q:q)
for rel in (-45.,-50.,-55.):
  T=np.zeros(8); C=[]; LV=[]
  for side in place:
    f=f"{P}{v}_{'boom' if side=='front' else side}.npz"
    if not os.path.exists(f): continue
    q=np.load(f); x,d=q["x"],q["d"]; i=[k for k,z in enumerate(q["z"]) if abs(z[0]-2.)<.01 and abs(z[1]-2.3)<.01][0]; A=20*np.log10(np.sqrt((np.abs(q["S"][i])**2).mean(-1))+1e-12); L=D0 if side in("west","east") else 15.
    out=next(w for w in V.WALLS if w["name"]==("facade" if side=="front" else side)); ops=[(a,b) for a,b,z0,z1,*_ in out["windows"] if z0<3]+[tuple(o[:2]) for o in out["doors"]]
    if not ops: print(side,"no opening on the ground floor"); 
    use=(x>1.)&(x<L-1.); ref=np.median(A[use][:,np.abs(d)<.15].max(1)); M=A-ref
    W=[(w["a"],w["b"],place[side](w["at"])) for w in V.WALLS if w.get("grp")=="in" and w["z"][0]<.1 and w["axis"]==("x" if side in("back","front") else "y")]
    near=np.array([[any(a-.3<X<b+.3 and -.3<D-p<.45 for a,b,p in W) for D in d] for X in x])
    # peaks in depth, 0.7 to 7 m
    pk=np.zeros_like(M,bool); r=4
    for j in range(r,len(d)-r):
        if .7<d[j]<min(7.,(L if side in("back","front") else 15.)): pk[:,j]=(M[:,j]>rel)&(M[:,j]==M[:,j-r:j+r+1].max(1))
    pk&=use[:,None]&~near
    # link peaks place to place (0.06 m jump, 0.2 m gap) to runs
    runs=[]; 
    for a in np.where(use)[0]:
        for j in np.where(pk[a])[0]:
            for u in runs:
                if 0<a-u[-1][0]<=2 and abs(j-u[-1][1])<=2: u.append((a,j)); break
            else: runs.append([(a,j)])
    lo,hi=x[use][0],x[use][-1]
    def share(op):
        s=0.; n=0.; ins=0.
        E=[e for o in op for e in o]
        for u in runs:
            l=(u[-1][0]-u[0][0]+1)*.1
            if l<.5: continue
            n+=l; ends=[x[u[0][0]],x[u[-1][0]]]; real=[e for e in ends if lo+.15<e<hi-.15]
            s+=l*any(abs(e-k)<.4 for e in real for k in E); ins+=sum(.1 for a,j in u if any(o[0]-.2<x[a]<o[1]+.2 for o in op))
        return np.array([n,s,ins])
    r0=share(ops); base=[]
    for _ in range(200):
        sh=R.uniform(0,L); base.append(share([((a+sh)%L,(a+sh)%L+(b-a)) for a,b in ops]))
    base=np.mean(base,0); cov=np.mean([any(o[0]-.2<X<o[1]+.2 for o in ops) for X in x[use]])
    long_=sum((u[-1][0]-u[0][0]+1)*.1 for u in runs if (u[-1][0]-u[0][0]+1)*.1>=.6*(hi-lo)); T[:4]+=[r0[0],r0[1],base[1],r0[2]]; T[4]+=r0[0]*cov; T[5]+=long_
    # level in front of an opening against 0.4 to 1.2 m beside it, false bins and true walls
    ino=np.array([any(o[0]+.1<X<o[1]-.1 for o in ops) for X in x])&use; bes=np.array([any(.4<o[0]-X<1.4 or .4<X-o[1]<1.4 for o in ops) and not any(o[0]-.4<X<o[1]+.4 for o in ops) for X in x])&use
    dd=(d>.7)&(d<7); g=lambda m,k:np.array([10*np.log10(np.mean(10**(M[m&k[:,j],j]/10))) if (m&k[:,j]).sum()>2 else np.nan for j in np.where(dd)[0]])
    gi,gb=g(ino,~near),g(bes,~near); loud=np.fmax(gi,gb)>rel; t=(gi-gb)[loud]; wt=[]
    for a,b,p in W:
        k=np.abs(d-p)<.2
        if k.sum() and p>.7:
            m1,m2=[z&(x>a+.2)&(x<b-.2) for z in(ino,bes)]
            if m1.sum()>2 and m2.sum()>2: wt.append(np.median(M[m1][:,k].max(1))-np.median(M[m2][:,k].max(1)))
    print(f"{rel:g} {side:5s} false {r0[0]:.1f} m | run ends at an opening edge {r0[1]/max(r0[0],.1):.2f}, chance {base[1]/max(r0[0],.1):.2f} | in front of an opening {r0[2]/max(r0[0],.1):.2f}, openings cover {cov:.2f} of the side | in runs over 0.6 of the side {long_/max(r0[0],.1):.2f} | loud false depths, in front minus beside: median {np.nanmedian(t) if len(t) else np.nan:.1f} dB, 10-90 % {np.nanquantile(t,[.1,.9]).round(1) if len(t) else ''} | same for true walls {np.round(wt,1)}")
  print(f"{v} {rel:g} ALL false {T[0]:.0f} m, end at edge {T[1]/T[0]:.2f} chance {T[2]/T[0]:.2f}, in front {T[3]/T[0]:.2f} cover {T[4]/T[0]:.2f}, long runs {T[5]/T[0]:.2f}")
