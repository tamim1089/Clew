"""AFTER the frozen score: how the both heights rule on G501 behaves with stricter limits. Exploratory; the limit is read off the same villa. Simulated."""
import numpy as np, lines4_two as R, lines4_plan as W, lines4_close as C, lines4 as Q, lines as Lz
P_,A,V=Lz.P,Lz.A,Lz.H.V; W_,D=float(A.W),float(A.DEPTH); T={a:[[float(t),[[float(p),float(q)] for p,q in s]] for _,t,s in P_.truth(a)] for a in "xy"}; M={}
for s,k in dict(front="boom",west="west",east="east",back="back").items():
    d=np.fromfile(f"data/err/soft0/spray_G501_h_{k}_cf0.3_rep.bin",np.float32).reshape(-1,5); w,dep=(W_,D) if s in("front","back") else (D,W_); M[s]=d[(d[:,0]>0)&(d[:,0]<w)&(d[:,1]>.2)&(d[:,1]<dep)]
nb={k:float(n["d"]) for k,n in V.OUT["neighbours"].items()}
for n,o in (("both",None),("low",R.LOW),("high",R.HIGH)):
    P=R.chances(M,W_,D,V.GAPS,V.DISTS,nb,one=o); r=[]
    for t in (.5,.8,.95,.98,.993,.998,.999):
        w=W.solve(R.House(W_,D),{a:P[a].clip(1e-4,.9995) for a in P},t); q=Q.Y.score(w,T); r.append("%g: %.0f shown, %.0f wrong"%(t,q[0],q[3]))
        if n=="both" and t==.98: keep=w
    print(n,"|","; ".join(r))
print("both, limit 0.98, lines:"); 
for a in "xy":
    for r in sorted(keep[a]): q=Q.Y.score({a:[r],"xy".replace(a,""):[]},T); print("  %s = %.2f, %.1f to %.1f, wrong %.1f of %.1f m"%("yx"["xy".index(a)],r[0],r[1],r[2],q[3],q[2]))
