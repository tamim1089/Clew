"""E2: one room behind a 20 cm concrete wall, a breathing person, gprMax 2D (TM).

Person: water-like box (er 50, sigma 1 S/m, plan section 10), 36 cm x 22 cm torso slice.
Chest positions 0, 1, ..., 5 mm toward the radar are simulated once each (1 mm cells, so the
motion is exact on the grid). A 32 s breathing signal at 0.25 Hz is then built by interpolating
the echo between neighbouring positions (the echo changes smoothly over 1 mm, lambda = 15 cm).
Then plan section 6: remove the still background, find the range bin that moves, FFT over time.

Usage (desktop, ~/clew): python sim/e2_breath.py run | cpu | analyse
"""
import os, sys, json, time, subprocess
import numpy as np

C = 299792458.0
OUT = os.path.expanduser("~/clew/e2")
CONDA = os.path.expanduser("~/miniconda3/bin/conda")
FC = 2e9
DX = 0.001
POS_MM = [0, 1, 2, 3, 4, 5]
X_DOM, Y_DOM = 3.0, 4.0
TX, RX = (1.475, 0.30), (1.525, 0.30)
BODY = (1.32, 1.68, 2.50, 2.72)          # x0 x1 y0 y1 at rest; breathing moves it toward y = 0
T_WIN = 28e-9
F_BREATH, T_OBS, FS_SLOW = 0.25, 32.0, 20.0


def write_in(mm):
    y0, y1 = BODY[2] - mm * 1e-3, BODY[3] - mm * 1e-3
    lines = ["#title: E2 room, breathing person", "#domain_mode: TM",
             f"#domain: {X_DOM} {Y_DOM} inf", f"#dx_dy_dz: {DX} {DX} {DX}", f"#time_window: {T_WIN}",
             f"#material: 5.24 {0.0462 * 2 ** 0.7822:.5f} 1 0 concrete",
             f"#material: 3.91 {0.0238 * 2 ** 0.16:.5f} 1 0 brick",
             "#material: 50 1.0 1 0 body",
             f"#waveform: ricker 1 {FC} pulse",
             f"#hertzian_dipole: z {TX[0]} {TX[1]} inf pulse", f"#rx: {RX[0]} {RX[1]} inf",
             f"#box: 0 0.80 0 {X_DOM} 1.00 inf concrete",            # outer wall
             "#box: 0.40 1.00 0 0.52 3.72 inf brick",                 # side walls
             "#box: 2.48 1.00 0 2.60 3.72 inf brick",
             f"#box: 0.40 3.60 0 2.60 3.72 inf brick",                # back wall
             f"#box: {BODY[0]} {y0:.4f} 0 {BODY[1]} {y1:.4f} inf body"]
    p = os.path.join(OUT, f"e2_{mm}mm.in")
    open(p, "w").write("\n".join(lines) + "\n")
    return p


def gprmax(p, gpu=True):
    cmd = [CONDA, "run", "-n", "gprMax-v4", "python", "-m", "gprMax", p, "--allow-underresolved"]
    if gpu:
        cmd.append("-gpu")
    t0 = time.time()
    r = subprocess.run(cmd, cwd=OUT, capture_output=True, text=True)
    return r.returncode == 0, time.time() - t0, (r.stdout + r.stderr)


def run():
    os.makedirs(OUT, exist_ok=True); log = {}
    for mm in POS_MM:
        ok, dt, txt = gprmax(write_in(mm))
        res_lines = [l for l in txt.splitlines() if "resolution" in l.lower() or "cells per" in l][:4]
        log[f"{mm}mm"] = dict(ok=ok, seconds=round(dt, 1), notes=res_lines)
        print(mm, "ok" if ok else "FAILED", f"{dt:.1f} s", flush=True)
        if not ok:
            print(txt[-1500:], flush=True)
    json.dump(log, open(os.path.join(OUT, "runlog_gpu.json"), "w"), indent=1)


def cpu():
    """Same 0 mm model on the CPU, for the run-time comparison the plan asks for."""
    os.makedirs(OUT, exist_ok=True)
    p = write_in(0); q = p.replace(".in", "_cpu.in")
    open(q, "w").write(open(p).read())
    ok, dt, txt = gprmax(q, gpu=False)
    json.dump(dict(ok=ok, seconds=round(dt, 1)), open(os.path.join(OUT, "runlog_cpu.json"), "w"))
    print("cpu", ok, f"{dt:.1f} s", flush=True)


def analyse():
    import h5py
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    traces = []
    for mm in POS_MM:
        with h5py.File(os.path.join(OUT, f"e2_{mm}mm.h5"), "r") as f:
            traces.append(f["rxs/rx1/Ez"][()]); dt = f.attrs["dt"]
    traces = np.array(traces); t = np.arange(traces.shape[1]) * dt
    ts = np.arange(0, T_OBS, 1 / FS_SLOW)
    disp_mm = 2.5 * (1 - np.cos(2 * np.pi * F_BREATH * ts))          # 0..5 mm chest motion
    k = np.clip(np.floor(disp_mm).astype(int), 0, len(POS_MM) - 2); w = (disp_mm - k)[:, None]
    slow = traces[k] * (1 - w) + traces[k + 1] * w                   # [slow time, fast time]
    rng = np.random.default_rng(2)
    out = {}
    for snr_db in (None, 0.0, -10.0):
        s = slow.copy()
        clutter_removed = s - s.mean(0, keepdims=True)
        sig_rms = np.sqrt((clutter_removed ** 2).mean(0)).max()
        if snr_db is not None:
            s = s + rng.normal(0, sig_rms * 10 ** (-snr_db / 20), s.shape)
        cr = s - s.mean(0, keepdims=True)
        gate = t > 12e-9                                               # behind the outer wall
        var = np.where(gate, cr.var(0), 0)
        ib = np.argmax(var)
        x = cr[:, ib] * np.hanning(len(ts))
        N = 1 << 14; X = np.abs(np.fft.rfft(x, N)); fr = np.fft.rfftfreq(N, 1 / FS_SLOW)
        band = (fr > 0.1) & (fr < 0.6)
        f_est = fr[band][np.argmax(X[band])]
        rng_m = (t[ib] - t[np.argmax(np.abs(traces[0]))]) * C / 2       # rough range from direct pulse
        key = "noise_free" if snr_db is None else f"snr_{snr_db:+.0f}dB"
        out[key] = dict(rate_hz=round(float(f_est), 4), bin_time_ns=round(float(t[ib] * 1e9), 2))
        if snr_db is None:
            fig, ax = plt.subplots(1, 3, figsize=(13, 3.4))
            ax[0].imshow(cr.T[gate][::20], aspect="auto", origin="lower", cmap="RdBu",
                         extent=[0, T_OBS, t[gate][0] * 1e9, t[gate][-1] * 1e9])
            ax[0].set_xlabel("slow time (s)"); ax[0].set_ylabel("echo time (ns)")
            ax[0].set_title("after background removal", fontsize=9)
            ax[1].plot(ts, cr[:, ib]); ax[1].set_xlabel("slow time (s)")
            ax[1].set_title(f"moving bin at {t[ib]*1e9:.1f} ns", fontsize=9)
            ax[2].plot(fr[band], X[band] / X[band].max()); ax[2].axvline(F_BREATH, ls="--", c="k")
            ax[2].set_xlabel("frequency (Hz)"); ax[2].set_title(f"estimate {f_est:.3f} Hz (true 0.25)", fontsize=9)
            fig.suptitle("E2: breathing behind 20 cm concrete, gprMax 2D at 2 GHz (simulated)", fontsize=10)
            fig.tight_layout(); fig.savefig(os.path.join(OUT, "e2.png"), dpi=110)
    gpu = json.load(open(os.path.join(OUT, "runlog_gpu.json")))
    cpu_s = json.load(open(os.path.join(OUT, "runlog_cpu.json")))["seconds"] if os.path.exists(os.path.join(OUT, "runlog_cpu.json")) else -1
    phase_rad = 4 * np.pi * 0.005 / (C / FC)
    summary = dict(breathing_rate_true_hz=F_BREATH, breathing_rate_est_hz=out["noise_free"]["rate_hz"],
                   by_noise=out, timing=dict(gpu_s=gpu["0mm"]["seconds"], cpu_s=cpu_s,
                                             cells=int(X_DOM / DX * Y_DOM / DX), steps_approx=int(T_WIN / (DX / (C * np.sqrt(2))))),
                   phase_swing_rad_model=round(float(phase_rad), 3),
                   resolution_notes=gpu["0mm"]["notes"],
                   note="person under-resolved inside (er 50 needs 0.7 mm at 6 GHz); surface echo dominates")
    json.dump(summary, open(os.path.join(OUT, "summary.json"), "w"), indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    {"run": run, "cpu": cpu, "analyse": analyse}[sys.argv[1]]()
