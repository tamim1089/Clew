"""Fox: how much of the scan is the furniture? G502 west, 1 m, low rows, two GPU scans of one batch: base and no_furn. Simulated."""
import numpy as np
A=np.load("results/neon/raw_hollow_G502_west_low_v1_base.npz"); B=np.load("results/neon/raw_hollow_G502_west_low_v2_no_furn.npz")
print({k:(A[k].shape,B[k].shape) for k in ('H_hollow','tx')}, "same positions", np.allclose(A['tx'],B['tx']) and np.allclose(A['rx'],B['rx']), "heights",np.unique(np.round(A['tx'][:,2],2)))
F=A['freqs'];w=np.hanning(len(F)); ax=np.arange(2048)/2048/(F[1]-F[0])*3e8/2
h=lambda X:np.fft.ifft(X*w,n=2048,axis=1)
a=h(A['H_hollow']);b=h(B['H_hollow']); ref=np.median(np.abs(a[:,(ax>.8)&(ax<1.3)]).max(1))**2
db=lambda x:10*np.log10(np.mean(np.abs(x)**2)/ref+1e-30)
for lo,hi in ((.8,1.3),(1.3,2),(2,3),(3,4),(4,6),(6,9),(9,13),(13,17)):
    s=(ax>=lo)&(ax<hi); print(f"range {lo:4.1f}-{hi:4.1f} m: scan {db(a[:,s]):6.1f}  change when furniture is removed {db(a[:,s]-b[:,s]):6.1f} dB under outer wall peak")
