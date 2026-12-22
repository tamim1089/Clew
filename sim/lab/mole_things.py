"""Mole: items not in Beaver's table. CALCULATED (physical optics of things_physics.py, G502 hollow block), nothing measured.
Run: /home/hex/ai-bridge/slot.sh env PYTHONPATH=sim:sim/lab .venv/bin/python sim/lab/mole_things.py"""
import numpy as np
import things_physics as P
F, C0, db, peak, echo, slab = P.F, P.C0, P.db, P.peak, P.echo, P.slab
D, H = 2.0, (0.5, 0.8, 1.2, 1.5)
wall = {h: P.inner(D, h) for h in H}
m = -np.ones_like(F, complex)
R = dict(P.R, glass=slab(*((6.31, .0036*(F/1e9)**1.3394)), 0.008)[0], ceramic=slab(6.0, 0.02, 0.012)[0],
         water=(1-np.sqrt(77-10j))/(1+np.sqrt(77-10j))*np.ones_like(F), cushion=slab(1.6, 0.005, 0.20)[0],
         hollowleaf=None)
# name, material, width, z0, z1
EXTRA = [("oven front","metal",0.6,0.0,0.9), ("wall kitchen units","chipboard",3.0,1.45,2.15), ("kitchen island marble","marble",2.0,0.0,0.9),
 ("steel sink bowl","metal",0.8,0.75,0.9), ("bathtub panel (water-free acrylic)","wood",1.7,0.0,0.55), ("bathtub full of water","water",1.7,0.1,0.5),
 ("shower glass","glass",0.9,0.0,2.0), ("toilet (ceramic)","ceramic",0.4,0.0,0.8), ("water heater (metal)","metal",0.45,1.8,2.4),
 ("TV screen","metal",1.5,1.0,1.8), ("armchair","sofa",0.9,0.0,0.9), ("floor seating cushions","cushion",3.0,0.0,0.45),
 ("office chair back","chipboard",0.45,0.5,1.0), ("chest of drawers","chipboard",1.0,0.0,0.9), ("bedside table","chipboard",0.5,0.0,0.55),
 ("desk front top","wood",1.2,0.72,0.75), ("cot bars (8 slats 3 cm)","wood",0.24,0.3,0.9), ("bunk bed upper","mattress",2.0,1.4,1.6),
 ("steel door 1.1 m","metal",1.1,0.0,2.1), ("glass sliding door 2 m","glass",2.0,0.0,2.1), ("garage door","metal",3.0,0.0,2.4),
 ("column 0.3 m concrete","marble",0.3,0.0,3.5), ("door frame steel strip 5 cm","metal",0.05,0.0,2.1), ("lintel strip 0.2 m (metal rim)","metal",0.9,2.1,2.3),
 ("door handle 15x3 cm","metal",0.15,1.0,1.03), ("threshold strip 1 cm","metal",0.9,0.0,0.01), ("plant pot (wet soil)","water",0.35,0.0,0.4),
 ("floor lamp pole","metal",0.04,0.0,1.6), ("mirror on wall 0.6 m","metal",0.6,1.0,1.8)]
print(f"front face at {D} m depth, straight on, dB against a whole inner block wall there; rows {H}")
for n, mat, w, z0, z1 in EXTRA:
    v = [db(peak(echo(R[mat], -w/2, w/2, 0.0, z0, z1, h, P.A_DIST+D), extra=P.T2)/wall[h]) for h in H]
    print(f"{n:36s} best {max(v):6.1f}  worst {min(v):6.1f}")

print("\nshut leaf |R| dB at 1.6/2.65/3.2/4.0/4.8 GHz")
solid = slab(2.0, P.door_sig, 0.04)[0]
# hollow leaf: two 4 mm wood skins, 32 mm air
def two_skins(skin=0.004, gap=0.032):
    r, t = slab(2.0, P.door_sig, skin); q = np.exp(-2j*2*np.pi*F/C0*gap)
    return r + t*t*r*q/(1-r*r*q)
for n, r in (("solid 40 mm wood", solid), ("hollow leaf 2x4 mm", two_skins()), ("inner block wall", P.R_IN)):
    print(f"{n:22s}", " ".join(f"{db(abs(r[np.argmin(abs(F-f*1e9))])):6.1f}" for f in (1.6,2.65,3.2,4.0,4.8)), f" band mean {db(np.sqrt(np.mean(abs(r)**2))):.1f}")

print("\ndip at the middle of an opening (dB weaker than whole wall), row 1.2 m, inner wall at 1.6 / 3.7 m depth")
def dip(w, Dd, R_leaf=None, h=1.2):
    r = P.A_DIST+Dd
    s = echo(P.R_IN, -60, 60, 0.0, 0.0, 3.5, h, r); hole = echo(-P.R_IN, -w/2, w/2, 0.0, 0.0, 2.1, h, r)
    extra = echo(R_leaf, -w/2+0.02, w/2-0.02, 0.0, 0.01, 2.09, h, r) if R_leaf is not None else []
    return db(peak(s, extra=P.T2)/peak(s+hole+extra, lo=r-0.1, hi=r+0.45, extra=P.T2))
for w in (0.10, 0.35, 0.45, 0.7, 0.9, 1.4, 2.0):
    print(f"  width {w:4.2f} m: {dip(w,1.6):5.1f} {dip(w,3.7):5.1f}")
print("  shut wood leaf 0.9:", f"{dip(.9,1.6,P.R_DOOR):.1f} {dip(.9,3.7,P.R_DOOR):.1f}", " hollow leaf:", f"{dip(.9,1.6,two_skins()):.1f} {dip(.9,3.7,two_skins()):.1f}",
      " steel leaf:", f"{dip(.9,1.6,m):.1f} {dip(.9,3.7,m):.1f}")
gyp = None
def gypsum():
    r, t = slab(*P.itu("plasterboard"), 0.0125); q = np.exp(-2j*2*np.pi*F/C0*0.075)
    return r + t*t*r*q/(1-r*r*q)
g = gypsum()
print("\ngypsum stud wall |R| band mean dB", f"{db(np.sqrt(np.mean(abs(g)**2))):.1f}", "block", f"{db(np.sqrt(np.mean(abs(P.R_IN)**2))):.1f}")

print("\nleaf standing at an angle: sideways offset along the row where it faces the antenna (R = range to hinge)")
for th in (10, 30, 45, 60, 90):
    print(f"  {th:2d} deg: at 2.6 m {2.6*np.tan(np.radians(th)) if th<90 else float('inf'):.1f} m, at 4.7 m {4.7*np.tan(np.radians(th)) if th<90 else float('inf'):.1f} m")

# stairs: riser+tread corners of the villa stairs (14 steps, 0.28 run, 0.25 rise), seen from the front at x in the middle
print("\nstairs: path to the inner corner of each step (antenna y=-1.0); a corner sends back only if the antenna is above its tread")
for h in (0.5, 1.2, 1.5, 4.0):
    steps = [(i, np.hypot(0.6+i*0.28+1.0, h-i*0.25)) for i in range(14) if h > i*0.25]
    d = np.diff([r for _, r in steps])
    print(f"  row {h} m: {len(steps)} corners; range step between neighbours " + (f"{d.min()*100:.0f} to {d.max()*100:.0f} cm" if len(d) else "-"))
lam = C0/3.2e9
for r in (3.0, 5.0):
    w = np.sqrt(lam*r/2); l = 0.20
    sig = 8*np.pi*w**2*l**2/lam**2 * 0.45**4
    a_c = np.sqrt(sig/(4*np.pi))/r**2; a_w = 0.45/(2*r)
    print(f"  one corner at {r} m: sigma {sig:.1f} m2, {20*np.log10(a_c/a_w):.1f} dB against a whole block wall at the same range")
for n, L in (("rows 0.5 to 1.5", 1.0), ("rows 4.0 and 4.3", 0.3), ("rows 0.5 to 4.3 (drone plus ground)", 3.8)):
    print(f"height cell, {n}: " + ", ".join(f"{lam*r/(2*L):.2f} m at {r} m" for r in (3, 8)))
