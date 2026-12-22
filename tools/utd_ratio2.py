# Backscatter from a straight horizontal edge, UTD (Kouyoumjian-Pathak), F=1 (checked: no shadow boundary nearby).
# Luebbers lossy form: D = D1 + D2 + Rn*D3 + R0*D4 (PEC: R_soft=-1, R_hard=+1).
# Soft = E parallel to edge = H-pol here; hard = E perpendicular = V-pol. Output |D_V/D_H| in dB.
import numpy as np
def fres(psi, ec):
    s, c2 = np.sin(psi), np.cos(psi)**2
    r = np.sqrt(ec - c2)
    return (s - r)/(s + r), (ec*s - r)/(ec*s + r)        # soft (TE), hard (TM)
def terms(n, phi):
    ct = lambda x: 1/np.tan(x)
    return 2*ct(np.pi/(2*n)), ct((np.pi+2*phi)/(2*n)), ct((np.pi-2*phi)/(2*n))
def ratio(n, phi, ec=None):
    d12, d3, d4 = terms(n, phi)
    if ec is None:
        ds, dh = d12 - d3 - d4, d12 + d3 + d4
    else:
        rs0, rh0 = fres(abs(np.sin(phi)) and np.arcsin(abs(np.sin(phi))), ec)
        psin = n*np.pi - phi
        rsn, rhn = fres(np.arcsin(abs(np.sin(psin))), ec)
        ds, dh = d12 + rsn*d3 + rs0*d4, d12 + rhn*d3 + rh0*d4
    return 20*np.log10(abs(dh/ds))
ec = 5.24 - 0.65j      # ITU-R P.2040 concrete at 3.2 GHz (sigma = 0.0462 f^0.7822 S/m)
# edges as half-planes (thin-slab model): (name, y_edge, z_edge, screen direction +1 up / -1 down)
edges = [("boundary-wall top", -2.0, 2.5, -1), ("window lintel", 0.0, 2.2, +1), ("window sill", 0.0, 1.0, -1),
         ("slab edge", 0.0, 3.5, -1)]
for name, ye, ze, sd in edges:
    out = []
    for h in (0.3, 0.5, 0.7):
        dy, dz = -3 - ye, h - ze
        # phi from the street-side face of the screen (which points along sd*z), rotating toward -y
        phi = np.arctan2(-dy, sd*dz) % (2*np.pi)
        out.append(f"h={h}: phi'={np.degrees(phi):.0f}, PEC {ratio(2, phi):.1f} dB, concrete {ratio(2, phi, ec):.1f} dB")
    print(name, "|", "; ".join(out))
