"""E1: one 20 cm concrete wall, metal target 2 m behind it, gprMax 2D (TM), GPU.

For each Ricker centre frequency fc in 1..5 GHz, three models:
  W  = wall only, WT = wall + target, T = target only (no wall).
Target echo through the wall = WT - W (the wall echo cancels). Free-space target echo = T (gated).
Measured: apparent shift of the target (should be d*(sqrt(er)-1), plan 5.3), two-way wall loss
(compare plan 5.2 slab loss), and the link margin left at each frequency (plan 5.4 budget).

Cell size follows gprMax's own rule (docs/source/examples_simple_2D.rst): one tenth of the
shortest wavelength, taken at ~3x the Ricker centre frequency, inside the slowest material.

Usage (desktop, from ~/clew): python e1_wall.py run | analyse
"""
import os, sys, json, time, subprocess
import numpy as np

C = 299792458.0
ER, D_WALL = 5.24, 0.20                       # ITU-R P.2040 concrete, wall thickness (m)
FCS = [1e9, 2e9, 3e9, 4e9, 5e9]
OUT = os.path.expanduser("~/clew/e1")
GPRMAX_PY = os.path.expanduser("~/miniconda3/envs/gprMax-v4/bin/python")
CONDA = os.path.expanduser("~/miniconda3/bin/conda")

# geometry (m): antenna 0.5 m in front of the wall, target 2 m behind the wall's back face
X_DOM, Y_DOM = 2.0, 3.3
TX, RX = (0.975, 0.30), (1.025, 0.30)
WALL_Y0, WALL_Y1 = 0.80, 0.80 + D_WALL
TGT, TGT_R = (1.0, WALL_Y1 + 2.0), 0.05
T_WIN = 24e-9


def sigma(fc):
    return 0.0462 * (fc / 1e9) ** 0.7822       # ITU-R P.2040 concrete conductivity, S/m


def cell(fc):
    return C / (3.0 * fc * np.sqrt(ER)) / 10.0


def write_in(fc, kind):
    dx = cell(fc)
    name = f"e1_{int(fc/1e9)}GHz_{kind}"
    lines = [f"#title: E1 {kind} fc={fc/1e9:.0f} GHz",
             "#domain_mode: TM",
             f"#domain: {X_DOM} {Y_DOM} inf",
             f"#dx_dy_dz: {dx:.6f} {dx:.6f} {dx:.6f}",
             f"#time_window: {T_WIN}",
             f"#material: {ER} {sigma(fc):.6f} 1 0 concrete",
             f"#waveform: ricker 1 {fc} pulse",
             f"#hertzian_dipole: z {TX[0]} {TX[1]} inf pulse",
             f"#rx: {RX[0]} {RX[1]} inf"]
    if "W" in kind:
        lines.append(f"#box: 0 {WALL_Y0} 0 {X_DOM} {WALL_Y1} inf concrete")
    if "T" in kind:
        lines.append(f"#cylinder: {TGT[0]} {TGT[1]} 0 {TGT[0]} {TGT[1]} inf {TGT_R} pec")
    path = os.path.join(OUT, name + ".in")
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")
    return path


def run():
    os.makedirs(OUT, exist_ok=True)
    log = {}
    for fc in FCS:
        for kind in ("W", "WT", "T"):
            p = write_in(fc, kind)
            t0 = time.time()
            # conda run activates the env, which supplies a gcc that nvcc accepts (system gcc 15 is refused)
            r = subprocess.run([CONDA, "run", "-n", "gprMax-v4", "python", "-m", "gprMax", p, "-gpu"],
                               cwd=OUT, capture_output=True, text=True)
            dt = time.time() - t0
            ok = r.returncode == 0
            log[os.path.basename(p)] = dict(seconds=round(dt, 2), ok=ok,
                                            tail=(r.stdout + r.stderr)[-600:])
            print(f"{os.path.basename(p)}: {'ok' if ok else 'FAILED'} {dt:.1f} s", flush=True)
            if not ok:
                print(r.stderr[-1500:], flush=True)
    json.dump(log, open(os.path.join(OUT, "runlog.json"), "w"), indent=1)


def load(fc, kind):
    import h5py
    with h5py.File(os.path.join(OUT, f"e1_{int(fc/1e9)}GHz_{kind}.h5"), "r") as f:
        ez = f["rxs/rx1/Ez"][()]
        dt = f.attrs["dt"]
    return np.arange(len(ez)) * dt, ez


def envelope(x):
    n = len(x); X = np.fft.fft(x); h = np.zeros(n)
    h[0] = 1; h[1:(n + 1) // 2] = 2
    if n % 2 == 0:
        h[n // 2] = 1
    return np.abs(np.fft.ifft(X * h))


def analyse():
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    res = []
    fig, axs = plt.subplots(len(FCS), 1, figsize=(9, 2.1 * len(FCS)), sharex=True)
    for ax, fc in zip(axs, FCS):
        t, w = load(fc, "W"); _, wt = load(fc, "WT"); _, tt = load(fc, "T")
        echo_w = wt - w                                  # target echo seen through the wall
        gate = t > 12e-9                                 # direct coupling and wall echo are earlier
        e1, e0 = envelope(echo_w), envelope(np.where(gate, tt, 0))
        i1 = np.argmax(np.where(gate, e1, 0)); i0 = np.argmax(np.where(gate, e0, 0))
        shift = (t[i1] - t[i0]) * C / 2
        loss2 = 20 * np.log10(e0[i0] / e1[i1])
        # wall echo alone: W minus T before 10 ns (T has only the direct coupling that early;
        # its target echo arrives after ~17 ns)
        ew = envelope(np.where(t < 10e-9, w - tt, 0)); iw = np.argmax(ew)
        res.append(dict(fc_GHz=fc / 1e9, cell_mm=round(cell(fc) * 1e3, 3),
                        t_free_ns=round(t[i0] * 1e9, 3), t_wall_ns=round(t[i1] * 1e9, 3),
                        shift_measured_m=round(shift, 4),
                        loss_two_way_measured_dB=round(loss2, 2),
                        target_below_wall_echo_dB=round(20 * np.log10(ew[iw] / e1[i1]), 2)))
        ax.plot(t * 1e9, tt / np.abs(tt[gate]).max(), lw=0.7, label="target, no wall")
        ax.plot(t * 1e9, echo_w / np.abs(tt[gate]).max(), lw=0.7, label="target through wall (WT minus W)")
        ax.set_xlim(12, 24); ax.set_ylim(-1.2, 1.2)
        ax.set_ylabel(f"{fc/1e9:.0f} GHz")
    axs[0].legend(loc="upper right", fontsize=7); axs[-1].set_xlabel("time (ns)")
    fig.suptitle("E1: target echo with and without a 20 cm concrete wall (gprMax 2D, simulated)")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "e1_traces.png"), dpi=110)

    # model numbers from plan 5.2/5.3 for comparison
    pred_shift = D_WALL * (np.sqrt(ER) - 1)
    Gam = (1 - np.sqrt(ER)) / (1 + np.sqrt(ER)); surf_dB = -10 * np.log10(1 - Gam ** 2)
    for r in res:
        f = r["fc_GHz"] * 1e9
        alpha = sigma(f) / 2 * 376.73 / np.sqrt(ER) * 8.686          # dB/m, low-loss formula
        r["loss_two_way_model_dB"] = round(2 * (alpha * D_WALL + 2 * surf_dB), 2)
        r["shift_predicted_m"] = round(pred_shift, 4)
    # link margin with the plan 5.4 budget, scaled from its 2 GHz example (modelled):
    # at 2 GHz, one wall crossed twice: +26 (narrow filter) +26 (400 steps) +20 (100 positions)
    # -21 (legal power) = +51 dB. Other frequencies: subtract the extra measured wall loss and
    # the lambda^2 term of the radar equation. N walls: each extra wall adds its two-way loss.
    r2 = next(r for r in res if r["fc_GHz"] == 2.0)
    for r in res:
        extra = (r["loss_two_way_measured_dB"] - r2["loss_two_way_measured_dB"]) \
                + 20 * np.log10(r["fc_GHz"] / 2.0)
        m1 = 51.0 - extra
        r["margin_1_wall_dB_modelled"] = round(m1, 1)
        r["walls_before_margin_gone_modelled"] = round(1 + max(m1, 0) / r["loss_two_way_measured_dB"], 1)
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
    fc = [r["fc_GHz"] for r in res]
    ax[0].plot(fc, [r["loss_two_way_measured_dB"] for r in res], "o-", label="measured (gprMax)")
    ax[0].plot(fc, [r["loss_two_way_model_dB"] for r in res], "s--", label="model, plan 5.2")
    ax[0].set_xlabel("centre frequency (GHz)"); ax[0].set_ylabel("two-way wall loss (dB)"); ax[0].legend()
    ax[1].plot(fc, [r["shift_measured_m"] * 100 for r in res], "o-", label="measured (gprMax)")
    ax[1].axhline(pred_shift * 100, ls="--", c="k", label="predicted d(sqrt(er)-1)")
    ax[1].set_xlabel("centre frequency (GHz)"); ax[1].set_ylabel("apparent target shift (cm)")
    ax[1].legend(); fig.suptitle("E1 summary (simulated)"); fig.tight_layout()
    fig.savefig(os.path.join(OUT, "e1_summary.png"), dpi=110)
    runlog = json.load(open(os.path.join(OUT, "runlog.json")))
    json.dump(dict(results=res, runlog={k: v["seconds"] for k, v in runlog.items()},
                   geometry=dict(tx=TX, rx=RX, wall_y=[WALL_Y0, WALL_Y1], target=TGT, target_r=TGT_R,
                                 er=ER, note="2D TM: target is an infinite PEC cylinder")),
              open(os.path.join(OUT, "summary.json"), "w"), indent=1)
    for r in res:
        print(r)


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
