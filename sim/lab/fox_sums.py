"""Fox: small sums behind items.md (range repeat, cells, angles, heights, position error, shift, far wall). Calculated."""
import numpy as np
c=3e8; B=3.2e9; lam=c/3.2e9
print("cell m",c/2/B,"repeat m: 8 MHz step",c/2/8e6,"4 MHz",c/2/4e6,"cells",18.74/(c/2/B))
print("wall at 20 m appears at",20-18.74,"m; spreading against 1 m",20*np.log10(1/20),"dB")
print("angles over 15 m at +-45 deg",4*15*np.sin(np.pi/4)/lam,"step m",lam/4/np.sin(np.pi/4))
print("height cell at 4 m, 1 m of rows",lam*4/2,"heights in 3.5 m",3.5/(lam*4/2))
for d in (.002,.005,.01,.02): print("position rms %g mm: %.1f dB"%(d*1e3,-4.343*(4*np.pi*d/lam)**2))
for er in (2.5,5): print("shift at 45 deg, 20 cm, er",er,.2*np.sin(np.pi/4)*(1-np.cos(np.pi/4)/np.sqrt(er-.5)))
for snr in (14,35): print("noise-only depth bound mm at",snr,"dB:",1e3*c/(4*np.pi*.924e9*np.sqrt(2*10**(snr/10))))
