"""Difference of scans of the same places, in dB of the first one: whole signal, and inside the house only (0.5 to 11 m behind the outer wall). Simulated. Usage: edge_raw.py <normal.npz> <other.npz> ..."""
import sys, numpy as np
A = np.load(sys.argv[1]); f = A["freqs"]; d = float(-np.median(A["tx"][:, 1])); w = np.hanning(len(f) + 2)[1:-1]; L = np.arange(2 * (d + .5), 2 * (d + 11), .05); P = np.exp(2j * np.pi * np.outer(f, L) / 299792458.0); In = lambda H: (H * w) @ P; a = A["H"]; ai = In(a)
for q in sys.argv[2:]:
    B = np.load(q); assert np.allclose(A["tx"], B["tx"]) and np.allclose(A["rx"], B["rx"]); b = B["H"]; p = lambda x, y: 10 * np.log10((abs(x - y) ** 2).sum() / (abs(x) ** 2).sum()); print(q.split("_h_")[1], "formula", B["edge_fix"], "against", A["edge_fix"], f"difference {p(a, b):.1f} dB, inside the house {p(ai, In(b)):.1f} dB of the inside signal", flush=True)
