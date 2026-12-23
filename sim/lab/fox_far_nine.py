import sys,glob; sys.path[:0]=["sim","sim/lab"]
import numpy as np, crane_far_c as C
for f in sys.argv[1:]:
    q=C.load(f); P=C.places(q); n=sum(map(len,P)); v=q["v"]; A=q["Az"]
    M=C.lines(q,"C"); s,w,_,d=C.score(q,M); m25=C.score(q,M,2.5)[0]
    best=(0,None,None); any20=0
    for lim in np.arange(-60,-14,1.0):
        N=C.lines(q,"C",lim)
        if not N: continue
        a,b,_,dd=C.score(q,N)
        if b<=.20 and a>best[0]: best=(a,lim,b,C.score(q,N,2.5)[0])
    pk=0; lv=[]
    for k,m in enumerate(P):
        col=A[k]
        ip=[i for i in range(1,len(v)-1) if col[i]>=col[i-1] and col[i]>=col[i+1] and col[i]>-900]
        for z in m:
            near=[i for i in ip if abs(v[i]-z)<=.2]; pk+=bool(near)
            if near: lv.append(max(col[i] for i in near))
    lo=C.lines(q,"C",-80.0); allshown=C.score(q,lo)[0]; allwrong=C.score(q,lo)[1]
    print(f.split("raw_hollow_")[1][:-4],f"places {n} | rule C shown {s:.2f} wrong {w:.2f} walls moved 2.5 m {m25:.2f} | best limit at 0.20 wrong (truth picks): shown {best[0]:.2f} lim {best[1]} moved {best[3] if best[1] is not None else 0:.2f} | a peak within 0.2 m of the wall {pk/n:.2f}, its median level {np.median(lv):.1f} dB | no limit: shown {allshown:.2f} wrong {allwrong:.2f}")
    z=np.load(f); tx=z["tx"]; print("   pairs",len(tx),"heights",sorted(set(np.round(tx[:,2],2).tolist())),"walk",round(float(tx[:,0].min()),1),round(float(tx[:,0].max()),1))
