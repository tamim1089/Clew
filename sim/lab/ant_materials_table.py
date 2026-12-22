"""Writes docs/materials.md: two-way loss of wall and door materials at 1, 2.4, 3.2 and 5 GHz, dry and damp, and what it means from 20 m.
Measured values are typed in from the named source (one way, doubled here) or read from NIST's polynomials (ant_nist.py); the rest is calculated here (flat sheet, straight on). Run: ... ant_materials_table.py"""
import io, sys, contextlib, numpy as np
sys.path[:0] = ["sim", "sim/lab"]
with contextlib.redirect_stdout(io.StringIO()): import ant_nist as N
FS = (1.0, 2.4, 3.2, 5.0); c0 = 299792458.; E0 = 8.8541878128e-12
def itu(a, b, c, d): return lambda f: (a * f ** b, c * f ** d)
CONC, MARB, GLASS, PLB = itu(5.24, 0, .0462, .7822), itu(7.074, 0, .0055, .9262), itu(6.31, 0, .0036, 1.3394), itu(2.73, 0, .0085, .9395)
def flat(layers, damp=False, extra=None):
    """two-way loss (dB) through flat layers [(thickness m, material or None for air)], averaged over +-0.2 GHz"""
    out = {}
    for f0 in FS:
        p = []
        for f in np.linspace(f0 - .2, f0 + .2, 21):
            w = 2e9 * np.pi * f; k0 = w / c0; M = np.eye(2, dtype=complex)
            for d, m in layers:
                if m is None: e = 1 + 0j
                else:
                    er, sig = m(f); e = er - 1j * sig / (w * E0)
                    if damp: e = e.real * 1.3 * (1 - 1j * (-e.imag / e.real + .05))
                n = np.sqrt(e); n = n if n.imag <= 0 else -n; q = k0 * n * d
                M = M @ np.array([[np.cos(q), 1j * np.sin(q) / n], [1j * n * np.sin(q), np.cos(q)]])
            if extra: Y = 1 / extra(f); M = M @ np.array([[1, 0], [Y * 376.73, 1]])
            t = 2 / (M[0, 0] + M[0, 1] + M[1, 0] + M[1, 1]); p.append(abs(t) ** 4)
        out[f0] = -10 * np.log10(np.mean(p))
    return out
def nist(*names):
    out = {}
    for f in FS:
        def one(n, g): v = N.db(n, g); return None if v is None else float(v)
        vals = []
        for n in names:
            if f == 2.4:
                a, b = one(n, 2.0), one(n, 3.2); v = None if a is None or b is None else a + (b - a) / 3
            else: v = one(n, f)
            if v is not None: vals.append(v)
        out[f] = 2 * float(np.median(vals)) if vals else None
    return out
def two(d): return {f: (None if d.get(f) is None else 2 * d[f]) for f in FS}
def add(a, d): return {f: (None if a[f] is None else a[f] + d[f]) for f in FS}

NL = "https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf"; WL = "https://www.am1.us/wp-content/uploads/Documents/E10589_Propagation_Losses_2_and_5GHz.pdf"
ZL = "https://vbn.aau.dk/ws/files/287592036/mat_attenuation_VBN.pdf"; NY = "https://arxiv.org/abs/2405.01362"
hb = nist("CB1"); wet_hb = add(hb, {1.0: 1.3, 2.4: 1.3, 3.2: 2.0, 5.0: 4.1})
ws = lambda f: (2.2, .02 * f)          # AAC: assumed eps 2.2, conductivity 0.02 S/m per GHz
stone = lambda f: (7.0, 2 * np.pi * f * 1e9 * E0 * 7.0 * .02)
foil = lambda f: 1 / (3.5e7 * 9e-6) + 0j
brick = nist("B1"); brick[2.4] = 8.9
glass_c = flat([(.006, GLASS)]); 
R = []   # name, what, dry, damp, dry source, damp source
R.append(("Hollow block", "20 cm", hb, wet_hb, f"measured, [NIST]({NL}) block CB1; 2.4 GHz read between 2.0 and 3.2", f"NIST dry plus the wet-minus-dry of the cinder block in a [Magis report]({WL}) (1 GHz value carried down from 2.3 GHz)"))
R.append(("Solid block", "20 cm concrete block", flat([(.2, CONC)]), flat([(.2, CONC)], True), f"calculated, ITU-R P.2040 concrete, ant_materials_table.py; a lab measurement of a 10 cm solid block agrees roughly ([Aalborg]({ZL}))", "calculated, damp ASSUMED"))
R.append(("Brick", "9 to 10 cm, one leaf", brick, brick, f"measured, [NIST]({NL}) B1; 2.4 GHz from a [Magis report]({WL}) at 2.3 GHz", f"the [Magis report]({WL}) measured wet brick the same as dry"))
R.append(("AAC light block", "20 cm", flat([(.2, ws)]), flat([(.2, ws)], True), "calculated, ASSUMED permittivity 2.2. One lab wall of unknown thickness gave 9 dB two-way dry and 17 wet at 2.4 GHz ([Tallinn study](https://doi.org/10.17770/etr2017vol3.2619), seen only as a search summary)", "calculated, damp ASSUMED"))
conc = nist("C18", "C28", "C38", "C48", "C58", "C78", "C88")
R.append(("Plain concrete", "20 cm", conc, {f: None for f in FS}, f"measured, [NIST]({NL}), middle of 7 mixes; 2.4 GHz read between", "not measured; NIST concrete was young, so it may already be damp"))
rc = nist("RC881", "RC882")
R.append(("Concrete with steel bars", "20 cm, 1 to 2 % steel", rc, {f: None for f in FS}, f"measured, [NIST]({NL}) RC881 and RC882", "not measured"))
sp = [(.08, CONC), (.10, lambda f: (1.05, 0.)), (.06, CONC)]
R.append(("Precast sandwich panel", "8 cm concrete, 10 cm foam, 6 cm concrete", flat(sp), flat(sp, True), "calculated, ASSUMED build, no steel; with a steel mesh in each skin it is worse", "calculated, damp ASSUMED"))
gy = [(.0125, PLB), (.07, None), (.0125, PLB)]
R.append(("Gypsum board wall", "two boards on studs", flat(gy), flat(gy, True), f"calculated, ITU-R P.2040; [NIST]({NL}) and a [Magis report]({WL}) measure one board at about 1 dB two-way or less", "calculated, damp ASSUMED"))
R.append(("Wood door", "38 mm solid pine", nist("L15D"), nist("L15W"), f"measured on pine boards, [NIST]({NL}) L15D; a 45 mm door gave 12 dB two-way at 6.75 GHz ([New York University]({NY}))", "measured, NIST wet pine (below 3 GHz its curve is not usable)"))
steel = {f: 86. for f in FS}
R.append(("Steel door", "steel skin", steel, steel, f"measured 86 dB two-way at 6.75 GHz only ([New York University]({NY})); carried down to these tones, not measured there", "water does not change it (reasoned)"))
R.append(("Clear glass", "6 mm pane", glass_c, glass_c, f"calculated, ITU-R P.2040; a [Magis report]({WL}) 2.5 mm pane: 1 and 3 dB two-way", "a wet film not measured"))
coat = {1.0: 50., 2.4: 50., 3.2: None, 5.0: None}
R.append(("Coated (low-e) glass", "modern double glazing", coat, coat, f"measured, mean of 10 windows 0.4 to 2.7 GHz 47 to 53 dB two-way, [Aalborg University]({ZL}); single windows 30 to 100. Above 2.7 GHz not measured", "same"))
R.append(("Foil insulation", "9 um aluminium", flat([(.001, None)], extra=foil), flat([(.001, None)], extra=foil), "calculated, sheet formula; real walls leak at joints and edges, so take it as 'blind', not as the number", "same"))
R.append(("Stone cladding", "3 cm stone", flat([(.03, stone)]), flat([(.03, stone)], True), "calculated, ASSUMED permittivity 7; no air gap, no metal anchors; add it to the wall behind", "calculated, damp ASSUMED"))
R.append(("Marble", "3 cm", flat([(.03, MARB)]), flat([(.03, MARB)], True), "calculated, ITU-R P.2040; add it to the wall behind", "calculated, damp ASSUMED"))
st = {1.0: None, 2.4: 29.4, 3.2: None, 5.0: 27.2}
R.append(("Plaster on wire mesh", "26 mm stucco on diamond mesh", st, st, f"measured at 2.3 and 5.25 GHz, [Magis report]({WL}); add it to the wall behind. Thin square wire lath is far less, about 2 dB two-way", "not measured"))

def walls(l):   # dB two-way -> can inner walls behind it be drawn
    return "?" if l is None else "likely" if l <= 35 else "doubtful" if l <= 49 else "no"
def person(l, margin_at_25):
    if l is None: return "?"
    spare = margin_at_25 - (l - 25) - 25 - 10          # minus the garden wall the line to a body still crosses
    return "in reach" if spare >= 20 else "close" if spare >= 0 else "no"
def val(v): return "?" if v is None else f"{v:.0f}" if v < 100 else ">100"
md = ["**The radar can't look into a house whose outside walls are poured concrete (with or without steel bars) or are lined with metal (foil, sheet, metal cladding).**", "",
      "# What the radar can and can't see through, from 20 m outside the garden wall", "",
      "We have measured no UAE wall and surveyed no villa, so we don't know how many houses are of which kind.", "",
      "## Loss through the wall, there and back, in dB (dry / damp)", "",
      "Bigger is worse. Every 10 dB is ten times weaker. `?` means we have no number.", "",
      "| material | build | 1 GHz | 2.4 GHz | 3.2 GHz | 5 GHz |", "|---|---|---|---|---|---|"]
def shown(n, x, f, damp):
    if n == "Brick" and f == 3.2: return "15 to 30"                                   # NIST 30; a straight line between the Magis report's 2.3 and 5.25 GHz gives 15
    if damp and f == 5.0 and n in ("Solid block", "AAC light block", "Precast sandwich panel"): return "?"   # an assumption on top of a calculation: not shown
    return val(x[f])
for n, w, d, m, s1, s2 in R: md.append(f"| {n} | {w} | " + " | ".join(f"{shown(n, d, f, False)} / {shown(n, m, f, True)}" for f in FS) + " |")
md += ["", "## What it means at 20 m (dry / damp): this material as the outside wall, straight on", "",
       "| material | walls behind it seen | person behind it, 1 microwatt wide radio | person, 25 mW at 2.4 GHz | person, licensed 1 W |", "|---|---|---|---|---|"]
for n, w, d, m, s1, s2 in R:
    def cell(x):
        mid = [x[f] for f in (2.4, 3.2) if x[f] is not None]; a = float(np.mean(mid)) if mid else x[1.0]
        p24 = x[2.4] if x[2.4] is not None else a; p32 = x[3.2] if x[3.2] is not None else a
        one = "?" if a is None else "no"
        return walls(a), one, person(p24, 63), person(p32, 77)
    a, b = cell(d), cell(m); md.append(f"| {n} | " + " | ".join(f"{x} / {y}" for x, y in zip(a, b)) + " |")
md += ["", "## How the verdicts are made", "",
       "- Set-up: radar 20 m outside a 2 m garden wall, on a 2.3 to 2.8 m pole or a drone. Doors and windows are openings in a wall: their rows say what gets through the opening.",
       "- **Walls** (one inner wall behind): likely up to 35 dB, which is what our simulated houses bore from 1.0 m (`sim/lab/ant_recipes.py`). Doubtful up to 49 dB: from 20 m an inner wall gains about 14 dB against the outer wall on distance alone (calculated, `sim/lab/claude_far_sums.py`). No far scan has confirmed either, so nothing here says yes. Neighbours' walls can draw false lines (simulated).",
       "- **Person** (5 m inside, 120 s of listening): the noise sums in `sim/lab/claude_far_sums.py` give 17, 63 and 77 dB over noise through a 25 dB house wall for the three radios. From a pole the line to a body also crosses the garden wall, taken as another 25 dB. In reach = 20 dB or more to spare over a 10 dB detection line; close = 0 to 20 dB; no = less than that.",
       "- **In reach does not mean found.** The sums count noise only. Shake of the antenna, clutter and the person's pose are left out. Only a drone at about 9 m looks over the garden wall to a body (36 of 40 practice villas, `sim/lab/ant_far_rows.py`) and gets about 25 dB back.",
       "- **A fuller sum is much less hopeful.** With body angles counted and the line going through the garden wall, 25 mW with two units on opposite sides, 8 minutes each, finds a standing person about 23 times in 100 and a sitting one 3 in 100; with 64 minutes in all, about 35 and 6 (calculated, `sim/lab/wolf_far.py`, `sim/lab/ant_person_bridge.py`; house and garden wall 25 dB each).",
       "- **1 microwatt**: at most 17 dB over noise before the garden wall (same script), so no from a pole.",
       "- The UAE radar rule covers about 1 m from a wall and bars aircraft (TDRA rules), so 20 m and drones need a permit for police and rescue.", "",
       "## Where each number comes from", "", "| material | dry | damp |", "|---|---|---|"]
for n, w, d, m, s1, s2 in R: md.append(f"| {n} | {s1} | {s2} |")
md += ["", "Brick at 3.2 GHz is a range because the two sources disagree there: NIST reads 11 dB two-way at 2 GHz and a flat 30 dB from 3 GHz up on its brick, while the Magis brick (a different wall) rises steadily from 9 dB at 2.3 GHz to 29 dB at 5.25. The verdicts use 30. Solid block, AAC and sandwich panel are calculated only; their damp figure at 5 GHz is left as ?. ", "Two-way is taken as twice the one-way figure. 'Damp ASSUMED' means permittivity times 1.3 and loss tangent plus 0.05, our guess, not a measurement. Script: `sim/lab/ant_materials_table.py`; NIST curves: `sim/lab/ant_nist.py`."]
open("docs/materials.md", "w").write("\n".join(md) + "\n"); print("\n".join(md[6:48]))
