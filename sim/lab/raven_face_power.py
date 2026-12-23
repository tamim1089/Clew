"""Does cancelling the face echo in hardware add receiver range? Face echo at the receiver against the sender's leak. Calculated, mirror law for a flat wall."""
import numpy as np
eirp, gr, face_db, R = 14.0, 6.0, -7.8, 22.0; lam = 299792458 / 3.2e9
face = eirp + gr + 20 * np.log10(lam / (4 * np.pi * 2 * R)) + face_db
print(f"face echo at the receiver: {face:.0f} dBm (sender {eirp:.0f} dBm radiated, receive antenna {gr:.0f} dBi, face {face_db} dB, {R:.0f} m, 3.2 GHz)")
for iso in (15, 25, 35, 55): print(f"isolation {iso} dB: leak {8 - iso:.0f} dBm, {8 - iso - face:.0f} dB above the face echo")
