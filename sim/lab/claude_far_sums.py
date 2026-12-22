"""First sums for 20 m outside the garden wall. Calculated, nothing simulated. House face 22.1 m away (garden 2.1 m deep), garden wall 2.0 m high.
Spread of a flat wall 20 log(2R), of a person 40 log R. Losses: outer block 25 dB two ways, inner wall reflects -10 dB, person 0.3 m2 with 5 mm breathing (-5 dB)."""
import numpy as np
L = lambda x: 10 * np.log10(x); K = -174; lam = .094; F0 = 22.1
print("depth m | wall: 1.0 m -> far, fall dB | person: fall dB | inner wall against outer wall: 1.0 m -> far (spread only)")
for d in (2, 5, 8, 12): print(f"{d:5d} | {20*np.log10((F0+d)/(1+d)):5.1f} | {40*np.log10((F0+d)/(1+d)):5.1f} | {-20*np.log10(1+d):6.1f} -> {-20*np.log10((F0+d)/F0):5.1f}")
R = F0 + 5; eirp, G = -30, 8
w = eirp + G + 20*np.log10(lam/(4*np.pi*2*R)) - 25 - 10; n = K + 30 + 10; g = L(401) + L(np.sqrt(lam*R)/.025)
print(f"wall 5 m inside, 1 microwatt: {w:.0f} dBm a tone, noise {n} dBm in 1 kHz; 401 tones and the places in one Fresnel zone add {g:.0f} dB: {w-n+g:.0f} dB over noise; through the garden wall too: {w-n+g-25:.0f} dB")
for name, e, l in (("wide radio, 1 microwatt", -30, .094), ("2.4 GHz, 25 mW", 14, .122), ("licensed, 1 W", 30, .094)):
    p = e + G + 20*np.log10(l) + L(.3) - 30*np.log10(4*np.pi) - 40*np.log10(R) - 25 - 5; print(f"person 5 m inside, {name}: {p:.0f} dBm, noise in 120 s {K - L(120) + 10:.0f} dBm, {p - (K - L(120) + 10):.0f} dB over noise at best; at 1.0 m it was {p - (K - L(120) + 10) + 40*np.log10(R/6):.0f}")
print("line over the garden wall (2.0 m high, 2.1 m before the house), antenna height -> lowest straight line at the house face / 5 m inside")
for h in (1.5, 2.3, 2.8, 4, 6, 9): s = (2.0 - h) / 20; print(f"  {h:3.1f} m -> {2.0 + s*2.1:.2f} / {2.0 + s*7.1:.2f} m   clear by {h-2.0:+.1f} m at the wall, first Fresnel zone there {np.sqrt(lam*20*7.1/27.1):.2f} m")
print(f"tones every 8 MHz repeat at 18.74 m: garden wall 20.0 -> {20-18.74:.2f}, house {F0-18.74:.2f} to {F0+15-18.74:.2f} m: garden and house stay apart; back garden wall {F0+15+2.1:.1f} m folds to {F0+17.1-37.47:.2f} m")
print("sharpness along the wall, 20 m walk:", " ".join(f"{f} GHz {.3/f*R/2/20*100:.0f} cm" for f in (1.5, 3.2, 4.8)))
