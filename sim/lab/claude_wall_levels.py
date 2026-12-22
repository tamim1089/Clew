import sys; sys.path[:0]=["sim","sim/lab"]
import numpy as np, crane_controls as C
S="/tmp/claude-1000/s/314614984985/scratchpad"
for h,c in (("G502",.12),("G503",.26)):
    q=np.load(f"{S}/AwAe_{h}.npz"); u,v=q["u"],q["v"]; W=[w for w in C.plan(h) if w["axis"]=="y"]; X=[w for w in C.plan(h) if w["axis"]!="y"]; has=np.array([(u>w["a"])&(u<w["b"])&~C.near(u,w["doors"],0) for w in W])
    for n,w in enumerate(W):
        for s,A in (("west",q["Aw"]),("east",q["Ae"])):
            k=np.flatnonzero(has[n]); fr=np.array([sum(has[m][i] and ((W[m]["at"]<w["at"]) if s=="west" else (W[m]["at"]>w["at"])) for m in range(len(W))) for i in k]); pos=w["at"]+(c if s=="west" else -c); g=np.abs(v-pos)<.12; far=(np.abs(v-pos)>.5)&(np.abs(v-pos)<1.2)
            for f in sorted(set(fr)):
                kk=k[fr==f]; 
                if len(kk)<4: continue
                L=A[kk][:,g].max(1); B=A[kk][:,far].max(1); d=w["at"] if s=="west" else 15-w["at"]; print(f"{h} {w['name']:12s} {s} depth {d:5.2f} m, {f} walls in front, {len(kk)*.1:.1f} m: level {np.median(L):6.1f} dB (loudest beside it {np.median(B):6.1f}), over -32.5 in {np.mean(L>-32.5):.2f}")
