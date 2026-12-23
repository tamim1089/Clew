"""Ant: ant_small.py scored again from its saved traces with the ground sheet's back edge cut out. SIMULATED. No trace.
  python3 -u sim/lab/ant_reread.py          on the card, after ant_small.py      CHECK=1 ... made-up echoes only
The sheet ends at y = -30, 7.9 m behind the antennas. That edge echoes at 8.3..8.8 m range and repeats every 18.74 m (8 MHz tone step), so it lands about 5 m behind the house face.
Cut: 7.6..9.0 m of range is set to zero in every sender-receiver range profile. A point of the picture is "not tested" when more than a tenth of its aperture weight fell in the cut
(its level could be 0.9 dB or more too low). A row with untested depths and nothing over the line is NOT a pass. Pass lines are ant_small.py's, unchanged. OLD = same code, nothing cut."""
import os, sys, tempfile
CHECK = os.environ.get("CHECK") == "1"
if CHECK: os.environ["OUT"] = tempfile.mkdtemp()
os.environ["TXT"] = os.devnull
A = {"__name__": "ant"}; exec(open("sim/lab/ant_small.py").read().split("\n# ---- 1:")[0], A)          # its shapes, grid and top(), nothing traced
np, F, C, XS, PX, DEPTH, top = (A[k] for k in ("np", "F", "C", "XS", "PX", "DEPTH", "top"))
SRC, TXT = A["OUT"], os.devnull if CHECK else os.environ.get("REREAD", "results/neon/ant_reread.txt")
CUT = (7.6, 9.0); N = 16384; df = F[1] - F[0]; w = np.hanning(len(F)); RNG = np.arange(N) / N * C / (2 * df); IN = (RNG >= CUT[0]) & (RNG <= CUT[1]); LOST = .1
LOW, HIGH, MID = A["LOW"], A["HIGH"], (2.3, 2.8)
def say(text):
    print(text, flush=True)
    with open(TXT, "a") as f: f.write(text + "\n")

def focus(T, Rx, i, j, h, rows):
    """like ant_small.focus: -> (old picture, cut picture, share of aperture weight lost at every point)"""
    old, new = np.zeros((2, len(PX), len(DEPTH)), complex); lost = np.zeros((len(PX), len(DEPTH))); total = 0.
    taper = np.sin(np.pi * ((T[j, 0] + Rx[i, 0]) / 2 - XS[0] + .1) / (XS[-1] - XS[0] + .2)) ** 2; z = float(np.mean(rows)); grid = np.arange(N + 1) / N
    for a in range(0, len(i), 256):
        g = np.fft.ifft(h[a:a + 256] * w, N, axis=1) * N; c = np.where(IN, 0, g)
        for n in range(len(g)):
            k = a + n; d = lambda p: np.sqrt((PX[:, None] - p[0]) ** 2 + (DEPTH[None] - p[1]) ** 2 + (z - p[2]) ** 2)
            tau = (d(T[j[k]]) + d(Rx[i[k]])) / C; u = (tau * df) % 1; turn = taper[k] * np.exp(2j * np.pi * F[0] * tau)
            for img, p in ((old, g[n]), (new, c[n])):
                p = np.r_[p, p[:1]]; img += turn * (np.interp(u, grid, p.real) + 1j * np.interp(u, grid, p.imag))
            r = u * C / (2 * df); lost += taper[k] * ((r >= CUT[0]) & (r <= CUT[1])); total += taper[k]
    return np.abs(old), np.abs(new), lost / total

def load(name):
    q = np.load(os.path.join(SRC, name + ".npz")); return q["i"], q["j"], q["h"]
def places(rows):
    return (np.array([(x + s, -A["R"], z) for z in rows for x in XS]) for s in (-.025, .025))
def look(name, rows):
    """-> [old dB, cut dB] against the blank wall from the same rows, and the not-tested mask"""
    T, Rx = places(rows); old, new, share = focus(T, Rx, *load(name), rows)
    if name.startswith("FACE"):
        m = np.abs(DEPTH) <= .15; REF[rows] = [x[(PX >= 5) & (PX <= 10)][:, m].max() or 1.0 for x in (old, new)]
    return [20 * np.log10(x / r + 1e-12) for x, r in zip((old, new), REF[rows])], share > LOST
REF = {}

def span(mask, d0, d1, skip=None):
    """depths in d0..d1 where any point of the lanes 3.5..11.5 m is not tested, as text ('' = none)"""
    md = (DEPTH >= d0) & (DEPTH <= d1)
    if skip: md &= np.abs(DEPTH - skip) >= .25
    bad = DEPTH[md & mask[(PX >= 3.5) & (PX <= 11.5)].any(0)]
    return f"{bad.min():.2f}..{bad.max():.2f} m" if len(bad) else ""
def score(row, label, pics, mask, d0, d1, skip=None, kind="pass"):
    """'nothing over -32 dB' rows: loudest level in d0..d1, old and on tested points only"""
    old, new = pics; o = top(old, d0, d1, skip=skip); n = top(np.where(mask, -999., new), d0, d1, skip=skip); gone = span(mask, d0, d1, skip)
    v = "read" if kind == "read" else "not passed" if n[0] > -32 else "nothing over -32 dB in the tested depths, not a full pass" if gone else "pass"
    say(f"{row} | {label}: OLD {o[0]:.1f} dB at {o[1]:.2f} m | NEW {n[0]:.1f} dB at {n[1]:.2f} m, not tested {gone or 'none'} | {v}")

def rows_():
    say(f"# cut {CUT[0]}..{CUT[1]} m of range; not tested = over {LOST:.0%} of aperture weight cut. SIMULATED.")
    for rows in (HIGH, LOW):
        pics, mask = look(f"FACE_ground_z{np.mean(rows):.2f}", rows)
        score("P2.4.19", f"wall with ground, rows {rows[0]}/{rows[1]}", pics, mask, 1.2, 9.0)
    look(f"FACE_ground_z{np.mean(MID):.2f}", MID)          # reference for the rest
    pics, mask = look("roof", MID); score("P2.3.10", "roof edge alone", pics, mask, 1.2, 9.0)
    pics, mask = look("gwall", MID); score("P2.1.2", "garden wall alone, outside 1.75..2.25 m", pics, mask, .25, 9.0, skip=2.0)
    pics, mask = look("gwall_face", MID); score("P2.1.2", "with the house face, 1.2 m or more", pics, mask, 1.2, 9.0, skip=2.0, kind="read")
    cat, mask = look("cat", MID); none, _ = look("cat_none", MID)
    c = [top(x, 1.62, 2.02, 6.5, 8.5)[0] for x in cat]; c0 = [top(x, 1.62, 2.02, 6.5, 8.5)[0] for x in none]; md = (DEPTH >= 1.62) & (DEPTH <= 2.02); gone = mask[(PX >= 6.5) & (PX <= 8.5)][:, md].any()
    say(f"P2.2.18 | cat place at 1.82 m: OLD {c[0]:.1f} dB (no cat {c0[0]:.1f}) | NEW {c[1]:.1f} dB (no cat {c0[1]:.1f}) | " + ("not tested" if gone else "pass" if c[1] <= -32 else "not passed here, echo may be too strong: stays test"))
    score("P2.2.18", "loudest 1.2 m or more, with cat", cat, mask, 1.2, 9.0, kind="read")
    r0, mask = look("room", MID); rc, _ = look("room_carpet", MID)
    md = (DEPTH >= 1.2) & (DEPTH <= 6); mx = (PX >= 3.5) & (PX <= 11.5); out = []
    for k, ok in ((0, np.ones_like(mask)), (1, ~mask)):
        loud = (np.maximum(r0[k], rc[k]) > -32)[mx][:, md] & ok[mx][:, md]; diff = np.abs(rc[k] - r0[k])[mx][:, md]
        out.append(f"{int(loud.sum())} cells over -32 dB, largest carpet change {diff[loud].max() if loud.any() else 0:.1f} dB")
    say(f"P5.7.28 | room at 1.2..6 m: OLD {out[0]} | NEW {out[1]}, not tested {span(mask, 1.2, 6) or 'none'} | read")
    T, Rx = places(MID); E = []
    for name in ("box06", "box12"):
        i, j, h = load(name); d = i == j; e = np.zeros((2, len(T)))
        e[0, i[d]] = (np.abs(h[d]) ** 2).mean(-1); g = np.abs(np.fft.ifft(h[d] * w, N, axis=1)) ** 2; e[1, i[d]] = g[:, ~IN].sum(-1); E.append(e)
    out = []
    for k in (0, 1):
        heard = (E[0][k] > 0) | (E[1][k] > 0); d = np.abs(10 * np.log10((E[1][k][heard] + 1e-30) / (E[0][k][heard] + 1e-30))) if heard.any() else np.zeros(1)
        out.append(f"largest change {d.max():.1f} dB, {int((d >= 3).sum())} of {int(heard.sum())} places at 3 dB or more")
    say(f"P5.8.4 | box 0.6 against 1.2 m deep: OLD {out[0]} | NEW, outside the cut only, {out[1]} | not tested: the box front at 4.9 m is inside the cut")
    say("done")

if CHECK:          # made-up echoes: a point 2 m behind the face must stay, one at the sheet edge's repeat (4.95 m) must go and be marked not tested
    T, Rx = places(MID); i = np.arange(len(T)); tau = lambda p: (np.linalg.norm(T - p, axis=1) + np.linalg.norm(Rx - p, axis=1)) / C
    edge = 2 * (8.3 + C / (2 * df)) / C          # delay of the edge's first repeat
    h = np.exp(-2j * np.pi * np.outer(tau(np.array([7.5, 2.0, 2.55])), F)) + np.exp(-2j * np.pi * np.outer(np.full(len(T), edge), F))
    old, new, share = focus(T, Rx, i, i, h, MID); m = share > LOST
    for d in (2.0, 4.95):
        kk = np.abs(DEPTH - d) <= .2; ii = (PX >= 7) & (PX <= 8); a, b = old[ii][:, kk].max(), new[ii][:, kk].max()
        print(f"point near {d} m: cut / old = {20 * np.log10(b / a + 1e-12):.1f} dB, not tested: {bool(m[ii][:, kk].any())}")
    print("not tested depths, lanes 3.5..11.5:", span(m, -.3, 9.0))
else: rows_()
