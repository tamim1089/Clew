"""Frozen UHF 0.5-1.5 GHz scorer & 8 m Kirchhoff SAR doorway readout (written BEFORE any UHF scan exists).

Primary frozen reading (per Gemini 12:21 & Claude 12:22 agreement in NIGHT.md):
- Full-band 0.5-1.5 GHz Blackman-Harris IFFT, normalized to house facade peak (+0 dB at y_face, NOT garden wall at -g).
- Start depth >= 1.2 m behind facade.
- Unseen strip: ONLY g +- 0.40 m left unjudged (Raven's not_judged rule printed beside v3 raw wrong).
- Primary frozen limit: -19.0 dB rel facade.
- Diagnostics printed beside it (never decide pass/fail): Crane's -12.6 dB, and secondary -29.0 dB (with +g and +2g +- 0.40 m masked).
- Doorway readout: compares 0.45 m aperture vs 8.0 m coherent Kirchhoff SAR backprojection (curved phase) on GF doorways vs solid walls.

Usage: OMP_NUM_THREADS=1 /home/hex/ai-bridge/slot.sh python3 sim/lab/neon_uhf_score.py <uhf_npz> [<uhf_npz2> ...]
"""
import os, sys, math, hashlib, tempfile, atexit, shutil, importlib
sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
from scipy.signal.windows import blackmanharris
import crane_far_v3 as V

C0 = 299792458.0
NEAR = 1.20
STRIP = 0.40
LIM_PRIMARY = -19.0
LIM_CRANE = -12.6
LIM_SECOND = -29.0

R, T = V.R, V.T

def unseen_uhf(q, depth, mask_2g=False):
    if mask_2g:
        return min(abs(depth - q["gap"]), abs(depth - 2.0 * q["gap"])) <= STRIP
    return abs(depth - q["gap"]) <= STRIP

def score_at_limit(q, lim, mask_2g=False, floors=("ground", "up"), shift=0.0):
    M_raw = R.lines(q, "C", lim)
    M = [(k, p) for k, p in M_raw if V.from_face(q, p) >= NEAR and not unseen_uhf(q, V.from_face(q, p), mask_2g)]
    W = [w for w in q["W"] if ("up" if w["z"][0] > 3 else "ground") in floors]
    every = R.places(dict(q, W=W), shift)
    seen = [[z for z in m if not unseen_uhf(q, V.from_face(q, z - shift), mask_2g)] for m in every]
    got = {}
    for k, p in M:
        got.setdefault(k, []).append(p)
    hit = sum(any(abs(z - p) <= 0.2 for p in got.get(k, [])) for k, m in enumerate(seen) for z in m)
    n_all = sum(map(len, every))
    n_seen = sum(map(len, seen))
    wrong_v3 = sum(not any(abs(z - p) <= 0.3 for z in seen[k]) for k, p in M)
    not_j = sum((not any(abs(z - p) <= 0.3 for z in seen[k])) and any(abs(z - p) <= 0.3 for z in every[k]) for k, p in M)
    wrong_v4 = wrong_v3 - not_j
    judged = len(M) - not_j
    return dict(hit=hit, n_all=n_all, n_seen=n_seen, wrong_v3=wrong_v3, wrong_v4=wrong_v4,
                drawn=len(M), judged=judged, not_j=not_j, M=M)

def sar_doorway_check(npz_path, q, ap_list=(0.45, 4.0, 8.0)):
    """Compare 0.45 m vs 4 m vs 8 m coherent Kirchhoff SAR backprojection on true GF walls & doorways."""
    d = np.load(npz_path)
    H = d["H_hollow"].astype(np.complex128)
    tx, rx, fr = d["tx"].astype(np.float64), d["rx"].astype(np.float64), d["freqs"].astype(np.float64)
    a = float(d["dist"])
    nf = len(fr); df = fr[1] - fr[0]
    win = blackmanharris(nf); win /= win.mean()
    nfft = 1 << int(math.ceil(math.log2(nf * 8)))
    P = np.fft.ifft(H * win[None, :], n=nfft, axis=1) * (nfft / nf)
    dL = C0 / (nfft * df)
    xm = 0.5 * (tx[:, 0] + rx[:, 0])
    # Outer-wall dielectric delay (first-order normal approximation)
    os.environ.update(VILLA=q["h"], HARD="1", SIDE=q["side"])
    import villa as Vi; importlib.reload(Vi)
    eps_out = Vi.HB_EPS * Vi.EPSF.get("out", 1.0)
    d_wall = 2.0 * Vi.EXT_T * (math.sqrt(eps_out) - 1.0)
    # Build shut-door lookup
    shut_boxes = {}
    for f in Vi.FURNITURE:
        if f["name"].startswith("door_"):
            shut_boxes.setdefault("_".join(f["name"].split("_")[1:-1]), []).append(f["box"])

    gf_walls = [w for w in q["W"] if w["z"][0] < 0.1 and len(w["doors"]) > 0]
    if not gf_walls:
        print("  [SAR doors] no GF facing walls with doors on this side")
        return
    for L_ap in ap_list:
        half = L_ap / 2.0
        open_dips, shut_dips = [], []
        for w in gf_walls:
            depth = V.from_face(q, w["at"])
            if depth < NEAR or unseen_uhf(q, depth, False):
                continue
            ss = np.arange(w["a"] + 0.15, w["b"] - 0.15, 0.15)
            vals, tags = [], []
            for sv in ss:
                # Classify solid wall vs open door vs shut door
                tag = "wall"
                for a0, b0 in w["doors"]:
                    if a0 + 0.10 <= sv <= b0 - 0.10:
                        mid = 0.5 * (a0 + b0)
                        is_shut = any(b[0] < mid < b[1] for b in shut_boxes.get(w["name"], [])) if w["axis"] == "x" else any(b[2] < mid < b[3] for b in shut_boxes.get(w["name"], []))
                        tag = "shut" if is_shut else "open"
                        break
                    elif a0 - 0.25 <= sv <= b0 + 0.25:
                        tag = "edge"
                        break
                if tag == "edge":
                    continue
                sel = np.abs(xm - sv) <= half
                if not np.any(sel):
                    continue
                # Coherent curved-phase Kirchhoff backprojection to (sv, depth)
                Lt = np.hypot(sv - tx[sel, 0], depth + a)
                Lr = np.hypot(sv - rx[sel, 0], depth + a)
                L = Lt + Lr + d_wall
                idx = L / dL
                i0 = np.clip(np.floor(idx).astype(np.int64), 0, nfft - 2)
                wt_lin = idx - i0
                Ps = P[sel]
                ar = np.arange(len(Ps))
                samp = ((1.0 - wt_lin) * Ps[ar, i0] + wt_lin * Ps[ar, i0 + 1]) * np.exp(2j * np.pi * fr[0] * L / C0)
                vals.append(20.0 * math.log10(abs(np.mean(samp)) + 1e-30))
                tags.append(tag)
            vals = np.array(vals); tags = np.array(tags)
            if np.any(tags == "wall"):
                w_med = float(np.median(vals[tags == "wall"]))
                if np.any(tags == "open"):
                    open_dips.extend((vals[tags == "open"] - w_med).tolist())
                if np.any(tags == "shut"):
                    shut_dips.extend((vals[tags == "shut"] - w_med).tolist())
        o_str = f"{np.median(open_dips):+5.1f} dB (n={len(open_dips)})" if open_dips else "none"
        s_str = f"{np.median(shut_dips):+5.1f} dB (n={len(shut_dips)})" if shut_dips else "none"
        print(f"  [SAR doors L_ap={L_ap:4.2f}m] open dip: {o_str} | shut dip: {s_str}")

def run_file(npz_path):
    print(f"== {os.path.basename(npz_path)}")
    ok, level, out, law = V.heard(npz_path)
    print(f"  face {'HEARD' if ok else 'NOT HEARD'}: {level:.1f} dB, {out:.0f} dB over median, {law:+.1f} dB vs S-band ref")
    q = R.load(npz_path)
    q["heard"] = ok
    for label, lim, m2g in [
        ("PRIMARY FROZEN (-19.0 dB, +g masked)", LIM_PRIMARY, False),
        ("DIAG Crane     (-12.6 dB, +g masked)", LIM_CRANE, False),
        ("DIAG 2nd-wall  (-29.0 dB, +g,+2g msk)", LIM_SECOND, True),
    ]:
        r = score_at_limit(q, lim, mask_2g=m2g, floors=("ground", "up"), shift=0.0)
        rg = score_at_limit(q, lim, mask_2g=m2g, floors=("ground",), shift=0.0)
        m1 = score_at_limit(q, lim, mask_2g=m2g, floors=("ground", "up"), shift=1.0)
        m2 = score_at_limit(q, lim, mask_2g=m2g, floors=("ground", "up"), shift=2.5)
        sh_all = r["hit"] / max(r["n_all"], 1)
        sh_seen = r["hit"] / max(r["n_seen"], 1)
        wr4 = r["wrong_v4"] / max(r["judged"], 1)
        wr3 = r["wrong_v3"] / max(r["drawn"], 1)
        sh_gf = rg["hit"] / max(rg["n_all"], 1)
        print(f"  {label}: SHOWN {sh_all:.2f} of {r['n_all']*.1:.1f}m ({sh_seen:.2f} looked) | GF {sh_gf:.2f} of {rg['n_all']*.1:.1f}m | wrong {wr4:.2f} of {r['judged']*.1:.1f}m (v3 {wr3:.2f}) | mv1m {m1['hit']/max(m1['n_all'],1):.2f} mv2.5m {m2['hit']/max(m2['n_all'],1):.2f}")
    sar_doorway_check(npz_path, q)

if __name__ == "__main__":
    for p in sys.argv[1:]:
        run_file(p)
