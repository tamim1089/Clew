import sys,time; sys.path[:0]=["sim","sim/lab"]
import numpy as np, echo5 as E, echo5c
D=np.load("results/oneside/around/echo5/band/dump_G501_back_s600000.npz"); d=float(D["d"]); y=E.LG/2-d; f=D["f"]; P=np.exp(-2j*np.pi*np.outer(E.LG,f)/E.C0); w=np.hanning(403)[1:-1]; WL=E.known("back"); t=time.time()
pic=lambda v: abs((v@P*w)@P.conj().T); m=(y>2.7)&(y<4)
for q in echo5c.rows(D):
    V=[D[f"V{k}"].astype(complex) for k in q]; zs=[D[f"z{k}"] for k in q]; M=echo5c.predict(V,None,zs,f,d,WL,rounds=2); x=D[f"x{q[0]}"]
    for k,(v,g) in enumerate(zip(V,M)):
        a,b=pic(v),pic(v-g); top=np.median(a[:,abs(y)<.4].max(1)); e0,e1=(a[:,m]**2).sum(1),(b[:,m]**2).sum(1); o=np.argsort(-e1)
        print(zs[k],"falls",round(10*np.log10(e0.sum()/e1.sum()),1),"dB; share of what is left in the worst 10 % of places",round(e1[o[:18]].sum()/e1.sum(),2),"at x",sorted(np.round(x[o[:8]],1).tolist()),"| fall away from windows (x 2 to 6)",round(10*np.log10(e0[(x>2)&(x<6)].sum()/e1[(x>2)&(x<6)].sum()),1),"dB, left there",round(10*np.log10(e1[(x>2)&(x<6)].mean()/top**2),1),f"{time.time()-t:.0f} s",flush=True)
