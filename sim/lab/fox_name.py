"""Fox: size class of each version 2 box. SIMULATED. Rule set on G502 and G503 boxes already scored (practice): tall if the
spot is lit (within 10 dB of its loudest row) up to 1.2 m or higher; else wide at 0.7 m or more, else narrow."""
import sys,os
import numpy as np
v=sys.argv[1]; pdir=sys.argv[2]   # fox_name.py <villa> <pictures dir>
src=open("sim/lab/fox_box2.py").read()
base=open("sim/lab/fox_box.py").read()
old="    return out\n\ndef score("
base=base.replace(old,'    return [o for o in out if o["b"] - o["a"] >= 0.2 and o["a"] >= 0.1 and o["b"] <= D - 0.1]\n\ndef score(')
base=base[:base.index('def line(label')]
tail='''
def rows(side):
    u=Z[side]["u"]; d=Z[side]["d"]; S=T.load(raw(side,"low_v1_base"),1); R={}
    for h in (0.5,0.8,1.2,1.5):
        m=(np.abs(S["tx"][:,2]-h)<0.01)&(np.abs(S["rx"][:,2]-h)<0.01)
        P,dL,f0=T.compress(S["H"][m],S["f"]); tx,rx=S["tx"][m],S["rx"][m]; every=np.ones(len(tx),bool)
        f=lambda ui,dd,P=P,dL=dL,f0=f0,tx=tx,rx=rx,every=every,h=h:np.abs(T.focus_column([P],dL,f0,tx,rx,S["a"],ui,dd,np.full(len(dd),h),every)[0])**2
        ref=np.median([f(x,np.arange(-0.05,0.051,0.01)).max() for x in np.arange(1.0,D-1.0,0.25)])
        R[h]=(f,ref)
    return R
for s in Z:
    R=rows(s)
    for q in boxes(Z[s],s,LIMIT,walls):
        width=q["b"]-q["a"]+0.08
        lv={h:max(10*np.log10(f(ui,np.arange(q["d"]-0.1,q["d"]+0.11,0.05)).max()/ref+1e-30) for ui in np.arange(q["a"],q["b"]+1e-6,0.08)) for h,(f,ref) in R.items()}
        top=max(h for h in lv if lv[h]>=max(lv.values())-10)
        kind="tall" if top>=1.2 else "low, 0.7 m or wider" if width>=0.7 else "low, narrower than 0.7 m"
        x=q["d"] if s=="west" else W-q["d"]; hit=score([q])
        truth=Hs["pieces"][list(hit)[0]]["name"] if hit else "nothing"
        print(f'BOX {villa} from {s}: x {x:.2f} y {q["a"]:.2f}-{q["b"]:.2f} | {kind}, lit to row {top} | scored: {truth}',flush=True)
'''
sys.argv=["fox_box.py","run",v,pdir];sys.path[:0]=["sim","sim/lab"]
exec(compile(base+tail,"fox_box","exec"),{"__name__":"__main__","__file__":os.path.abspath("sim/lab/fox_box.py")})
