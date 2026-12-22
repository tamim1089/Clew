"""20 m numbers for Ant's rows that were true only from 1 m. Calculated; garden walls of G501 to G540 are geometry only. Run: ... ant_far_rows.py"""
import sys, io, contextlib, numpy as np; sys.path[:0] = ["sim", "sim/lab"]
import villa as V, villa_gen as G, villa_hard as H
c = 3e8
# rough ground: line from a 2.8 m antenna to a 1 m body 27 m away
cosi = (2.8 + 1.0) / 27
for h in (.001, .005):
    for f in (1.6, 4.8): print(f"ground {h*1000:.0f} mm rough, {f} GHz, cos {cosi:.2f}: loses {20*np.log10(np.e)*0.5*(4*np.pi*h*cosi*f*1e9/c)**2:.3f} dB")
def N(T, rh, P=1010): T += 273.15; es = 6.112*np.exp(17.62*(T-273.15)/(T-30.03)); return 77.6*P/T + 3.73e5*rh*es/T**2
for a, b in (((25, .5), (40, .5)), ((35, .2), (35, .8))):
    d = abs(N(*a)-N(*b))*1e-6*2*27; print(f"air {a} to {b}: {d*1000:.1f} mm on a 54 m there-and-back path, {360*d*3.2e9/c:.0f} deg at 3.2 GHz, {360*d*4.8e9/c:.0f} deg at 4.8")
bh, gap = [], []
for s in range(501, 541):
    g = G.make(s); b = dict(g); o = g["OUT"]; b.update(CUSTOM=V.CUSTOM, BOUNDARY=dict(V.BOUNDARY, doors=[])); h = H.make(b, s, V.HB_EPS); bh.append(h["HARD_INFO"]["garden_wall_m"]); gap.append(float(np.median(list(o["gap"].values()))) if isinstance(o.get("gap"), dict) else 2.0)
bh, gap = np.array(bh), np.array(gap)
for z in (2.3, 2.8, 4.5, 6.0, 9.0):
    for inside in (0., 3.):
        line = z + (1.0 - z) * 20. / (20. + gap + inside)          # height of the straight line where it meets the garden wall
        print(f"antenna {z} m, body at 1 m height {inside:.0f} m inside: line passes over the garden wall in {np.sum(line > bh)} of 40 villas")
# one bend left? knife edge at the garden wall for the pole's line to a body 3 m inside
lam = c/3.2e9; z = 2.8; d1, d2 = 20., 2.0 + 3.
hh = np.median(bh) - (z + (1.0 - z)*d1/(d1+d2)); v = hh*np.sqrt(2*(d1+d2)/(lam*d1*d2)); J = 6.9 + 20*np.log10(np.sqrt((v-.1)**2+1)+v-.1)
print(f"median garden wall {np.median(bh):.2f} m stands {hh:.2f} m above that line: one-way bend loss {J:.0f} dB at 3.2 GHz (knife edge, ITU-R P.526)")
