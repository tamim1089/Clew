"""Pilot: what a wall-shape prior adds on top of rule D marks. Reads project code and maps, writes nothing in the project."""
import sys, json, os, numpy as np
P="/home/hex/Clew"; sys.path[:0]=[P+"/sim",P+"/sim/lab"]
import villas20_score as S, outside_filter as F, many_looks as M
XB=S.O.XBIN; ZT=2.7
looks="pole:2.6,boom:2.0,boom:2.55"
D=[M.look(os.environ.get("MAPS", P+"/data/pc1"),s) for s in looks.split(",")]
SH=[M.shielded(d,M.YP[s.split(":")[0]]) for d,s in zip(D,looks.split(","))]
base=M.fuse(D,1,1.5,0.2,SH)
def mk(pts):
    pts=np.array(sorted(pts)) if pts else np.zeros((0,2))
    return np.c_[pts, np.full(len(pts),ZT), np.zeros((len(pts),2))] if len(pts) else np.zeros((0,5))
grid_x=S.XC[(S.XC>0.05)&(S.XC<14.95)]
def lines(d, tol=0.08):
    "greedy depth lines: [y, x array]"
    out=[]; x,y=d[:,0],d[:,1]; left=np.ones(len(d),bool)
    while left.any():
        yy=y[left]; c=[len(np.unique(np.round(x[left][np.abs(yy-v)<=tol]/XB))) for v in yy]
        v=yy[int(np.argmax(c))]; k=left&(np.abs(y-v)<=tol)
        out.append((float(np.median(y[k])),np.unique(x[k]))); left&=~k
    return out
def draw(L, mode, g):
    pts=[]
    for yv,xs in L:
        have=list(xs)
        if mode=="gap":
            for a,b in zip(xs[:-1],xs[1:]):
                if b-a<=g: have+=list(grid_x[(grid_x>a)&(grid_x<b)])
        elif mode=="ext":
            for a,b in zip(xs[:-1],xs[1:]):
                if b-a<=1.5: have+=list(grid_x[(grid_x>a)&(grid_x<b)])
            have+=list(grid_x[(grid_x>=xs[0]-g)&(grid_x<xs[0])])+list(grid_x[(grid_x>xs[-1])&(grid_x<=xs[-1]+g)])
        elif mode=="full": have=list(grid_x)
        pts+=[(float(a),yv) for a in have]
    return mk(pts)
def split(d):
    "coverage of partitions and of back wall apart, and false length in metres (unique x bin, 5 cm depth)"
    W=S.facing(ZT); ins=set(S.INSIDE.tolist()); objs=S.O.scene_objects(0.0,3.5); at={}; bad=set()
    ix=np.clip(((d[:,0]+1.0)/XB).astype(int),0,len(S.XC)-1)
    for a,y,z in zip(ix,d[:,1],d[:,2]):
        a=int(a); at.setdefault(a,[]).append(float(y))
        if y<=0.3 or a not in ins: continue
        if not (any(a in b and abs(y-q)<=S.TOL_GHOST for _,q,b in W) or any(b[0]-.3<=S.XC[a]<=b[1]+.3 and b[2]-.25<=y<=b[3]+.25 and b[4]<=z+.3 and b[5]>=z-.3 for _,b in objs)): bad.add((a,int(round(y/0.15))))
    def cov(sel):
        v=[min((abs(q-y) for q in at.get(a,[])),default=9)<=S.TOL for n,y,b in W if sel(n,y) for a in sorted(b)]
        return [int(sum(v)),len(v)]
    return dict(part=cov(lambda n,y:n.startswith("g_")), back=cov(lambda n,y:n=="back"), false_m=len(bad)*XB)
R={"ruleD":F.stats(base,ZT)}
L=lines(base) if len(base) else []
for g in (0,0.7,1.5,3.0,99): R[f"gapfill_{g}"]=F.stats(draw(L,"gap",g),ZT)
for g in (0.5,1.0,2.0): R[f"extend_{g}"]=F.stats(draw(L,"ext",g),ZT)
R["fullwidth"]=F.stats(draw(L,"full",0),ZT)
# line prior on the weaker evidence: all outside-filtered marks, keep only strong depth lines
alld=np.concatenate(D) if D else np.zeros((0,5))
X={"ruleD":split(base)}
for g in (0,1.5,3.0,99): X[f"gapfill_{g}"]=split(draw(L,"gap",g))
X["fullwidth"]=split(draw(L,"full",0))
for S_ in (60,):
    for K in (1,2,3):
        cand=[]
        if len(alld):
            xi=np.round(alld[:,0]/XB).astype(int); y=alld[:,1]; used=[]
            ys=np.arange(0.5,12.4,0.02)
            score=np.array([len(np.unique(xi[np.abs(y-v)<=0.06])) for v in ys])
            for j in np.argsort(-score):
                if score[j]<S_ or len(cand)>=K: break
                if any(abs(ys[j]-u)<0.5 for u in used): continue
                used.append(ys[j]); k=np.abs(y-ys[j])<=0.06; cand.append((float(np.median(y[k])),np.unique(alld[k,0])))
        for mode,g in (("none",0),("gap",1.5),("full",0)):
            R[f"grid_s{S_}_k{K}_{mode}"]=F.stats(draw(cand,mode,g),ZT)
def extra_q(g):
    "only the filled cells (no rule D mark at that x within 0.12 m): what they land on; and door openings painted"
    W=S.facing(ZT); walls=[w for w in S.V.WALLS if w["axis"]=="x" and w["name"].startswith("g_")]
    d=draw(L,"gap",g); at={}; 
    for x,y in base[:,:2]: at.setdefault(int((x+1.0)/XB),[]).append(y)
    c=dict(wall=0,door=0,other=0)
    for x,y in d[:,:2]:
        a=int((x+1.0)/XB)
        if y<=0.3 or a not in set(S.INSIDE.tolist()) or any(abs(q-y)<=0.12 for q in at.get(a,[])): continue
        if any(a in b and abs(y-q)<=S.TOL_GHOST for _,q,b in W): c["wall"]+=1
        elif any(abs(y-w["at"])<=S.TOL_GHOST and any(p<=S.XC[a]<=q for p,q in w["doors"]) for w in walls): c["door"]+=1
        else: c["other"]+=1
    dd={}
    for name,dots in (("ruleD",base),("fill",d)):
        hit=tot=0
        for w in walls:
            for p,q in w["doors"]:
                for a in np.flatnonzero((S.XC>p)&(S.XC<q)):
                    tot+=1; hit+=any(int((x+1.0)/XB)==a and abs(y-w["at"])<=0.15 for x,y in dots[:,:2])
        dd[name]=[int(hit),int(tot)]
    return dict(cells=c,doors=dd)
E=extra_q(99)
print(json.dumps(dict(E=E,villa=os.environ["VILLA"],R=R,X=X)))
