"""Sums behind Otter's problem rows for 20 m outside the garden wall. Calculated, nothing traced.
G502 east side: garden 2.08 m, so the house face is 22.08 m from the radar, and the house is 15 m deep seen from there (11.43 m seen from front or back). Block figures from docs/debate/agents/otter/far_full_dry.txt (1.6 to 4.8 GHz).
Levels are against the house face echo at one antenna place unless said. Shape rules are ray optics: flat face, upright cylinder 10 log(a/(r+a)); good to about 6 dB for thin things."""
import numpy as np
D, g, W, H = 20.0, 2.08, 1.96, 15.0; R0 = D + g; lam = 299792458 / 3.2e9
R_OUT, R_IN, T_OUT, T_IN, T_BND = -7.8, -6.9, 23.7, 16.8, 21.8
L = lambda x: 10 * np.log10(x)
def knife(v): return 0.0 if v < -0.78 else 6.9 + 20 * np.log10(np.sqrt((v - .1) ** 2 + 1) + v - .1)
def cyl(a, r): return L(a / (r + a))

print("[GEOM] patch a flat wall answers from, sqrt(2 lam R):", " ".join(f"R {r:.0f} m {np.sqrt(2 * lam * r):.1f} m" for r in (22, 27, 33)))
print("[GEOM] lowest height seen straight over the garden wall: antenna h -> at house face / 5 m in:", " ".join(f"h {h}: {h - (h - W) * R0 / D:.2f}/{h - (h - W) * (R0 + 5) / D:.2f}" for h in (2.3, 2.8, 4.5, 6.0)))
print("[GEOM] sideways blur 5 m in at 3.2 GHz:", " ".join(f"walk {w} m: {lam / (4 * np.sin(np.arctan(w / 2 / (R0 + 5)))) * 100:.0f} cm" for w in (12, 20, 40)))
print(f"[GEOM] straight down angle to a 1 m target {np.degrees(np.arctan(1.5 / R0)):.1f} deg, to the ground path {np.degrees(np.arctan(3.5 / R0)):.1f} deg (antenna 2.5 m)")

for h in (2.3, 2.8):
    v = (h - W) * np.sqrt(2 * (2 * R0 + 2 * g) / (lam * R0 * 2 * g))
    lev = R_OUT + (-8.5) + L((R0 / (R0 + g)) ** 2) - knife(v)
    print(f"[COPY] house-gardenwall-house, row {h}: straight ray passes {h - W:.2f} m over the wall, edge loss {knife(v):.0f} dB, copy at {g} m inside at {lev:.0f} dB")
print(f"[COPY] same for a row under the wall (1.2, 1.5): {R_OUT - 8.5 + L((R0 / (R0 + g)) ** 2):.0f} dB")

for h in (2.5, 6.0, 10.0):
    print(f"[GROUND] antenna {h} m, target 1 m: mirrored ray is at {h - (h + 1) * D / R0:.2f} m at the garden wall ({'over' if h - (h + 1) * D / R0 > W else 'through the wall'}); path longer by {2 * h * 1 / R0 * 100:.0f} cm each way")
print(f"[GROUND] a ground path pays the garden wall {T_BND} dB two ways (12.5 at 1 to 2 GHz)")

for name, step in (("8 MHz", 8e6), ("4 MHz", 4e6), ("2 MHz", 2e6)):
    r = 299792458 / 2 / step; print(f"[FOLD] step {name}: repeats every {r:.2f} m; things {max(R0 - r, 0):.1f} to {max(R0 + H - r, 0):.1f} m from the radar, in front or behind, land inside the house")

print("[BEHIND] thing b m behind the radar: copy sits b m inside the house; with 8 MHz its own echo also lands (b + 18.74 - 22.08) m inside")
for name, R_o, shape, b in (("block wall 3 m", -8.5, 0, 3), ("house 15 m", -8.5, 0, 15), ("car side 3 m", 0, 0, 3), ("car side 12 m", 0, 0, 12), ("steel post 8 cm 3 m", 0, cyl(.04, 3), 3), ("water tank r 0.6 m 2 m", -2, cyl(.6, 2), 2),
                            ("team mate 2 m", -2, cyl(.15, 2), 2), ("team mate 4 m", -2, cyl(.15, 4), 4), ("own body 0.3 m", -2, cyl(.15, .3), 0.3), ("metal panel 45x40 2 m", 0, L(.18 / (lam * 2)) if .18 < lam * 2 else 0, 2)):
    out = []
    for fb in (20, 40):
        copy = -fb + R_o + shape + L((R0 / (R0 + b)) ** 2); own = -2 * fb + (R_o - R_OUT) + shape + L((R0 / b) ** 2)
        d = b + 18.74 - R0
        out.append(f"FB {fb}: copy {copy:.0f} dB, folded own echo {own:.0f} dB at {d:.1f} m" if 0 <= d <= H else f"FB {fb}: copy {copy:.0f} dB, own echo folds outside the house")
    print(f"[BEHIND] {name:24s} " + " | ".join(out))

print("[FRONT] thing a m in front of the facade: its own echo is a m in front of the house (harmless); face-thing-face copy is a m inside. Low things are also behind the garden wall.")
for name, R_o, a_r, a in (("1 m2 object 0.5 m out", 0, None, .5), ("metal units 0.6 m", 0, None, .6), ("gas bottle r 0.15, 0.3 m", 0, .15, .3), ("porch column r 0.15, 0.6 m", -8.5, .15, .6), ("cat r 0.1, 0.3 m", -2, .1, .3), ("pipe r 1.5 cm at foot", 0, .015, .1), ("hose r 1 cm wet", -2, .01, .1), ("sail post 8 cm 1 m", 0, .04, 1.0)):
    shape = min(0, 20 * np.log10({"1 m2 object 0.5 m out": 1.0, "metal units 0.6 m": 0.5}[name] / (lam * R0))) if a_r is None else cyl(a_r, R0); lev = R_OUT + R_o + shape
    print(f"[FRONT] {name:28s} {lev:.0f} dB at {a} m inside in the open; {lev - T_BND:.0f} dB if below the garden wall's shadow line")
for name, R_o, a_r, b in (("cat in garden straight", -2, .1, 1.5), ("person or bush r 0.15", -2, .15, 1.0)):
    print(f"[FRONT] direct echo {name}: {R_o - R_OUT + cyl(a_r, R0 - b):.0f} dB, {b} m in front of the face")

print(f"[NOISE] spread only, inner wall 5 m in against the outer wall: at 1 m {-20 * np.log10(6):.1f} dB, at 20 m {-20 * np.log10((R0 + 5) / R0):.1f} dB, so {20 * np.log10(6) - 20 * np.log10((R0 + 5) / R0):.0f} dB better; against noise it falls {20 * np.log10((R0 + 5) / 6):.0f} dB, a person {40 * np.log10((R0 + 5) / 6):.0f} dB")
print("[NOISE] from claude_far_sums.py: wall 5 m in at 1 microwatt 44 dB over noise (19 through the garden wall); person 5 m in 17 dB at best, 63 dB with 25 mW at 2.4 GHz")
r15 = 1.5; print(f"[MISC] house face echo itself falls {20 * np.log10(R0 / 1):.0f} dB from 1 m; a point thing falls {40 * np.log10(R0):.0f} dB, so points against walls lose {20 * np.log10(R0):.0f} dB")
print(f"[MISC] wet soil reflects 2 dB down, dry 11: 9 dB more, still under the {T_BND} dB of the garden wall on the way")
print(f"[MISC] roof edge 5 m above, antenna 2.5 m: straight distance {np.hypot(R0, 5 + 3 - 2.5):.2f} m, lands {np.hypot(R0, 5.5) - R0:.2f} m inside, seen {np.degrees(np.arctan(5.5 / R0)):.0f} deg up, beam loses {12 * (np.degrees(np.arctan(5.5 / R0)) / 65) ** 2:.1f} dB each way")
for n, h in (("balcony edge 3.5 m up, 0.5 m out", 3.5), ("rain spout 6 m up, 0.3 m out", 6.0), ("dish 4 m up", 4.0)):
    out = .5 if "balc" in n else .3
    print(f"[MISC] {n}: straight from 2.5 m it reads {np.hypot(R0 - out, h - 2.5) - R0:+.2f} m from the face (minus is in front)")
for tilt in (0, 20):
    a, b = 3.9 + tilt, 9.0 + tilt; print(f"[MISC] tilt {tilt} up: ground path weaker than target by {12 * ((b / 65) ** 2 - (a / 65) ** 2):.1f} dB one way")
print("[ADD] levels above are at one antenna place; in a focused picture a small thing gains on a flat wall by up to 20 log10(walk / patch) =", f"{20 * np.log10(12 / np.sqrt(2 * lam * R0)):.0f} dB for a 12 m walk")
for n, R_o, a in (("pipe r 1.5 cm on the wall foot", 0, .015), ("wet hose r 1 cm", -2, .01)):
    lev = R_o - R_OUT + cyl(a, R0); print(f"[ADD] direct echo {n}: {lev:.0f} dB open, {lev - T_BND:.0f} dB through the garden wall, reads {np.hypot(R0, 2.5) - R0:.2f} m behind the face from 2.5 m")
k = R_OUT + 20 * np.log10(min(1, 1.5 / (lam * R0))); print(f"[ADD] steel kitchen front 1.5 m2, 0.6 m out: face-steel-face copy {k:.0f} dB at 0.6 m inside, {k - T_BND:.0f} dB if in the shadow")
print(f"[ADD] roof tank 5 m behind the face, 7 m up, from 2.5 m: lands {np.hypot(R0 + 5, 4.5) - R0:.1f} m inside, seen {np.degrees(np.arctan(4.5 / (R0 + 5))):.0f} deg up")
print(f"[ADD] ledge up to 8 m high reads at most {np.hypot(R0, 5.5) - R0:.2f} m behind the face from 2.5 m")
print(f"[ADD] second round, wall 4 m in: spread against the first at 1 m {-20 * np.log10(9 / 5):.1f} dB, at 20 m {-20 * np.log10((R0 + 8) / (R0 + 4)):.1f} dB")
print(f"[ADD] rain 0.005 dB per 30 m (ITU-R P.838-3, source in P2.2.19) over {2 * (R0 + H):.0f} m: {0.005 * 2 * (R0 + H) / 30:.3f} dB")

# ---- after Lynx's second look: 1 copies from behind arrive by two equal paths (back lobe out, front home, and the reverse): up to +6 dB with one antenna
# 2 the garden-wall edge loss is Lynx's truncated mirror (sim/lab/lynx_recheck_otter.py): 10 and 15 dB, replaces the knife-edge lines [COPY] above for rows over the wall
for name, one, fb40 in (("block wall / shed 3 m", -30, -50), ("house 15 m", -33, -53), ("car 3 m", -21, -41), ("car 12 m", -24, -44), ("post 3 m", -40, -60), ("tank 2 m", -29, -49), ("mate 2 m", -34, -54), ("mate 4 m", -38, -58), ("own body", -27, -47), ("panel 2 m", -21, -41)):
    print(f"[BOTH] {name:22s} copy {one + 6} dB (front to back 20), {fb40 + 6} dB (40)")
r = (1 - np.sqrt(3.5)) / (1 + np.sqrt(3.5))           # smooth lossless block slab in air, eps 3.5 (villa.HB_EPS)
print("[SLAB] back face and repeats against the front face:", ", ".join(f"{20 * np.log10((1 - r * r) * abs(r) ** (2 * n)):.1f}" for n in range(4)), "dB")
chest = [h - (h - 1) * 20 / 27 for h in (2.3, 2.8)]
print(f"[THROUGH] straight ray to a 1 m target 5 m in is at {chest[0]:.2f} / {chest[1]:.2f} m at the garden wall, under 1.96: a person there pays it; 17 - 25 = -8 dB (25 dB as claude_far_sums.py), Lynx -10")
