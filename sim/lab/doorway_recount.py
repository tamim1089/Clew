"""Recount of the doorway test from the raw files, written without looking at doorway_table.py. Energy of the echo over the depths of the doorway, tracer over full field in dB; beside the doorway the same wall without a doorway is taken off first (as a field, in each solver). Simulated."""
import numpy as np, os
S = "/tmp/claude-1000/s/314614984985/scratchpad/"; F = np.linspace(1.6e9, 4.8e9, 401); C = 299792458.; w = np.hanning(401); R = np.arange(1., 4., .01); Z = np.exp(2j * np.pi * np.outer(R, F) * 2 / C) / w.sum(); RX = np.linspace(.1, .9, 9)
def prof(kind, name): h = np.load(f"{S}{kind}_{name.replace(' ', '_')}.npy"); return (h * w) @ Z.T * (np.sqrt(2 * R) if kind == "trc" else 1)
for t in ("", ", field across"):
    ref = np.median(abs(prof("fld", "doorway none, plain 10 cm wall" + t)).max(1) ** 2)
    for u, a0 in (("in front", 0.), ("1 m beside", 1.47)):
        x = np.linspace(-.47, .47, 95); r = (np.hypot(x[None] - a0, 1.8) + np.hypot(x[None] - a0 - RX[:, None], 1.8)) / 2; m = (R[None] > r.min(1)[:, None] - .1) & (R[None] < r.max(1)[:, None] + .15); L = {}
        for st in ("shut", "open"):
            for k in ("fld", "trc"):
                q = prof(k, f"doorway {st}, {u}{t}"); q = q - prof(k, "doorway none, plain 10 cm wall" + t) if u != "in front" else q; L[st, k] = 10 * np.log10((abs(q) ** 2 * m).sum() / ref)
        print(f"{u:10s} {t[2:] or 'field along':13s} tracer over full field: shut {L['shut','trc'] - L['shut','fld']:+5.1f}, open {L['open','trc'] - L['open','fld']:+5.1f} | shut minus open: full field {L['shut','fld'] - L['open','fld']:+5.1f}, tracer {L['shut','trc'] - L['open','trc']:+5.1f}")
