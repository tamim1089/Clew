"""Mole: houses raised above the yard. Which antenna heights (above the yard) still hear a doorway, a lying person, a sofa, a table. CALCULATED.
Plinth and floor fill are opaque; its top edge is treated as a knife edge (ITU-R P.526 J(v)), both ways. Flat faces by physical optics (things_physics).
Antennas 1 m in front of the outer wall. Run: PYTHONPATH=sim:sim/lab .venv/bin/python sim/lab/mole_raised.py"""
import numpy as np
import things_physics as P

A, lam, C0 = 1.0, 0.094, P.C0
ROWS = (0.5, 0.8, 1.2, 1.5, 1.8, 2.0, 2.3, 2.6, 2.9, 3.2)
FLOORS = (0.0, 0.45, 0.9)


def J(v):
    return 0.0 if v <= -0.78 else 6.9 + 20 * np.log10(np.sqrt((v - 0.1) ** 2 + 1) + v - 0.1)


def plinth(h, z, D, F):
    """dB lost both ways over the floor edge at the outer wall, antenna height h, target (or its mirror image) height z, D behind the wall."""
    if F <= 0:
        return 0.0
    zc = h + (z - h) * A / (A + D)
    v = (F - zc) * np.sqrt(2 * (A + D) / (lam * A * D))
    return 2 * J(v)


def door_share(h, D, F):
    """Share (amplitude, dB) of the wall echo at this height that comes from the doorway's own strip floor..floor+2.1."""
    return P.db(abs(P.rms_(P.F1(F, F + 2.1, h, A + D))))


P.rms_ = lambda x: np.sqrt(np.mean(np.abs(x) ** 2))


def face(h, D, F, z0, z1, width, gam):
    """Echo of an upright face standing on the indoor floor, direct plus floor-corner paths, each with its plinth loss. Level in dB (arbitrary zero)."""
    paths = P.echo(gam, -width / 2, width / 2, 0.0, z0, z1, h - F, A + D, floor=True)
    zs = ((z0 + z1) / 2 + F, F, F - (z0 + z1) / 2)          # height the ray aims at: direct, floor corner, floor-face-floor
    out = [(p[0] * 10 ** (-plinth(h, z, D, F) / 20), p[1]) for p, z in zip(paths, zs)]
    return P.db(P.peak(out, extra=P.T2))


def person(h, D, F):
    return plinth(h, F + 0.15, D, F)


for D in (2.0, 4.0):
    print(f"\nTarget {D} m behind the outer wall. Rows = antenna height above the YARD. dB lost against the same antenna height above the indoor floor on a level house.")
    print("floor  target      " + "".join(f"{h:>6.1f}" for h in ROWS))
    best0 = {}
    for F in FLOORS:
        person_row = [-person(h, D, F) for h in ROWS]
        sofa = [face(h, D, F, 0.0, 0.8, 2.0, P.R["sofa"]) for h in ROWS]
        table = [face(h, D, F, 0.70, 0.75, 1.4, P.R["wood"]) for h in ROWS]
        door = []
        for h in ROWS:
            share = door_share(h, D, F)                                        # about 0 dB when the strip is all doorway
            door.append(share - plinth(h, max(h, F + 0.3) if h < F + 1.8 else F + 1.8, D, F))
        if F == 0:
            best0 = dict(sofa=max(sofa), table=max(table))
        print(f"{F:4.2f}  door       " + "".join(f"{x:6.0f}" for x in door))
        print(f"      lying      " + "".join(f"{x:6.0f}" for x in person_row))
        print(f"      sofa       " + "".join(f"{x - best0['sofa']:6.0f}" for x in sofa))
        print(f"      table      " + "".join(f"{x - best0['table']:6.0f}" for x in table))
    print("  ground bounce (yard mirror) extra loss for a lying person, floor 0.9: " + " ".join(f"{plinth(-h, 0.9 + 0.15, D, 0.9) - person(h, D, 0.9):.0f}" for h in ROWS))

print("\nHeights above the indoor floor that lose at most 6 dB to the plinth for a lying person (floor 0.9):")
for D in (1.0, 2.0, 4.0, 8.0):
    ok = [c for c in np.arange(0.1, 2.51, 0.1) if person(0.9 + c, D, 0.9) <= 6]
    print(f"  {D} m deep: from {min(ok):.1f} m up" if ok else f"  {D} m deep: none up to 2.5 m")
