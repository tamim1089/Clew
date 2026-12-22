"""Hand formulas behind rows of docs/debate/agents/ant/items.md. All calculated."""
import numpy as np, glob
c = 3e8
for h in (.001, .003, .005):
    for f in (1.6, 4.8):
        for cosi in (1.0, .3): print(f"roughness {h*1000:.0f} mm, {f} GHz, cos {cosi}: echo loses {20*np.log10(np.e)*0.5*(4*np.pi*h*cosi*f*1e9/c)**2:.2f} dB")
print(f"motion: 1 m/s, sweep 0.1 s, centre/width 1 -> shift {1*0.1*1*100:.0f} cm; Doppler 1 m/s {2*1*3.2e9/c:.0f} Hz, 10 m/s {2*10*3.2e9/c:.0f} Hz")
def N(T, rh, P=1010): T += 273.15; es = 6.112*np.exp(17.62*(T-273.15)/(T-30.03)); e = rh*es; return 77.6*P/T + 3.73e5*e/T**2
for a, b in (((25, .5), (40, .5)), ((35, .2), (35, .8))):
    d = abs(N(*a)-N(*b))*1e-6*20; print(f"air {a} to {b}: {d*1000:.2f} mm over 20 m, {360*d*3.2e9/c:.1f} deg at 3.2 GHz")
lam = c/3.2e9
for name, r, L in (("pipe 2 cm x 1 m", .01, 1.0), ("cable 6 mm x 1 m", .003, 1.0)): print(f"{name}: broadside {10*np.log10(2*np.pi*r*L**2/lam):.1f} dBsm (optics formula, rough for a thin cable)")
n = np.sqrt(77); print(f"pool water eps 77 echo {20*np.log10((n-1)/(n+1)):.1f} dB")
