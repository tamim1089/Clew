import sys; sys.path[:0]=["sim","sim/lab"]
import numpy as np, echo5 as E
A,B=(np.load(f"results/oneside/around/echo5/band/dump_G501_back_s{n}.npz") for n in ("600000","2000000")); d=float(A["d"]); y=E.LG/2-d; f=A["f"]; P=np.exp(-2j*np.pi*np.outer(E.LG,f)/E.C0); w=np.hanning(403)[1:-1]; pic=lambda v: abs((v.astype(complex)@P*w)@P.conj().T); dB=lambda q: round(float(10*np.log10(q+1e-12)),1)
for k in range(8):
    a,b=pic(A[f"V{k}"]),pic(B[f"V{k}"]); x=A[f"x{k}"]; t=np.median(a[:,abs(y)<.4].max(1)); oa,ob=((q[:,abs(y)<.4].max(1)/t) for q in (a,b)); D=20*np.log10((oa+1e-9)/(ob+1e-9)); j=np.flatnonzero((abs(D)>3)&(np.maximum(oa,ob)>.1))
    print(A[f"z{k}"],"largest outer echo, dB of the median: 600k",dB(oa.max()**2),"2M",dB(ob.max()**2),"| median 600k 0, 2M",dB(np.median(ob)**2),"| places over 3 dB apart",len(j),"of",len(x),"x",sorted({round(float(q)*2)/2 for q in x[j]}))
    if k in (0,4): print("   x: outer 600k / 2M dB",[(round(float(x[i]),1),dB(oa[i]**2),dB(ob[i]**2)) for i in range(98,128,3)])
    print("   3 to 4 m, dB of the SAME median: whole walk",*(dB((q[:,(y>3)&(y<4)]**2).mean()/t**2) for q in (a,b)),"| x 2 to 6",*(dB((q[(x>2)&(x<6)][:,(y>3)&(y<4)]**2).mean()/t**2) for q in (a,b)),"| 0.5 to 1 m whole",*(dB((q[:,(y>.5)&(y<1)]**2).mean()/t**2) for q in (a,b)))
