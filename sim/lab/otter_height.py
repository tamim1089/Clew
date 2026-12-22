"""Otter. Which false marks move with our height, and where does the yard echo sit? G502 east, antennas 1.0 m from the house, rows 2.0 and 2.3 m.
Yard echo = scan with the yard minus scan without it (tracer not exactly repeatable, so only loud peaks count). Simulated. Also image-source predictions."""
import numpy as np
from scipy.signal.windows import blackmanharris
C=299792458.
D="results/neon/raw_hollow_G502_east_d100_%s_fb40.npz"
a,b=np.load(D%"none"),np.load(D%"noext")
T,R,f=a["tx"],a["rx"],a["freqs"]; assert np.allclose(T,b["tx"]) and np.allclose(R,b["rx"])
Ha,Hb=a["H_hollow"],b["H_hollow"]
sep=np.linalg.norm(T-R,axis=1); near=sep<0.35
w=blackmanharris(len(f)); N=8192; r=np.arange(N)*C/(2*(f[1]-f[0])*N); dep=r-1.0
def prof(H,sel):
    p=np.abs(np.fft.ifft(H[sel]*w,N,axis=1))**2
    return np.median(p,0)
ref=prof(Ha,near)[np.abs(dep)<0.25].max()
print("pairs",near.sum(),"tone step",(f[1]-f[0])/1e6,"MHz, fold",C/2/(f[1]-f[0]),"m")
def peaks(p,lo=0.35,hi=6.0,n=8):
    q=10*np.log10(p/ref+1e-30); k=[i for i in range(1,N-1) if lo<dep[i]<hi and q[i]>=q[i-1] and q[i]>q[i+1]]
    k=sorted(k,key=lambda i:-q[i]); out=[]
    for i in k:
        if all(abs(dep[i]-dep[j])>0.12 for j in out): out.append(i)
        if len(out)==n: break
    return " ".join(f"{dep[i]:.2f}m:{q[i]:.0f}" for i in sorted(out))
for z in (2.0,2.3):
    s=near&(np.abs(T[:,2]-z)<0.01)&(np.abs(R[:,2]-z)<0.01)
    print(f"row {z}: all     ",peaks(prof(Ha,s)))
    print(f"row {z}: no yard ",peaks(prof(Hb,s)))
    print(f"row {z}: yard    ",peaks(prof(Ha-Hb,s)))
    print(f"row {z}: predicted own wall by way of ground (corner) {np.hypot(1.0,z)-1.0:.2f} m, ground straight below {z-1.0:.2f} m")
