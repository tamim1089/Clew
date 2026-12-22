# Lynx: how far each fault moves a wall on the map. Calculated, flat slabs, straight-ray optics, 3.2 GHz.
import numpy as np
lam = 3e8/3.2e9
W = dict(block_outer=(0.20, 3.5), block_inner=(0.10, 3.5), concrete=(0.20, 5.24), gypsum=(0.10, 2.73))
print("extra apparent depth t(sqrt(eps)-1):", {k: f"{t*(e**.5-1)*100:.1f} cm" for k, (t, e) in W.items()})
for dt in (0.02,): print(f"thickness +-{dt*100:.0f} cm, eps 3.5: +-{dt*(3.5**.5-1)*100:.1f} cm")
for e in (2.5, 4.5): print(f"outer block 0.2 m, eps {e} instead of 3.5: {0.2*(e**.5-3.5**.5)*100:+.1f} cm")
print(f"hollow block (3.5) taken as solid concrete (5.24): {0.2*(5.24**.5-3.5**.5)*100:+.1f} cm")
for n in (1, 2, 3): print(f"behind outer + {n-1} inner walls: apparent shift {(0.2*(3.5**.5-1)+(n-1)*0.1*(3.5**.5-1))*100:.1f} cm")
for th in (15, 30, 45, 60):
    r = np.radians(th); ri = np.arcsin(np.sin(r)/3.5**.5)
    off = 0.2*np.sin(r-ri)/np.cos(ri); extra = 0.2*(3.5**.5/np.cos(ri) - 1/np.cos(ri)*np.cos(r-ri))
    print(f"seen at {th} deg: sideways shift {off*100:.1f} cm, extra path {extra*100:.1f} cm")
for a in (0.5, 1, 2): print(f"row tilted {a} deg to the wall: depth error {np.tan(np.radians(a))*5*100:.0f} cm at 5 m along the walk")
for s in (0.002, 0.005, 0.01, 0.02):
    ph = 4*np.pi*s/lam; print(f"own position error {s*1000:.0f} mm rms: phase {np.degrees(ph):.0f} deg, summed image loses {4.343*ph**2:.1f} dB")
for g in (0.05, 0.10): print(f"rounding to a {g*100:.0f} cm grid: up to {g/2*100:.1f} cm, rms {g/12**.5*100:.1f} cm")
for d in (2, 4, 6):    # flat wall parallel to facade seen from antennas 1 m out: mirror point straight ahead
    print(f"wall {d} m inside: the echo's mirror point is straight ahead; a wall end shifts at most by the beam, +-{np.tan(np.radians(30))*(d+1):.1f} m of walk hears it within 30 deg")
