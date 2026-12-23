"""Lynx: one scan window, old code against new, on the card. Simulated. Run from the repo root on the Colab machine, never on the laptop:
  python3 -u sim/lab/lynx_window_test.py [G502 front 20]        dry (laptop, no trace): python -B sim/lab/lynx_window_test.py dry
The change: claude_far_windows.py keeps only H_hollow, yet every window also sums the solid-slab answer H (every path times 401 tones, on the one processor core). "new" skips that sum; the rays,
the filters and H_hollow's own code are untouched. Three traces of the same window, each in a fresh process: old (also fills the kernel cache), new, old again.
Pass line, written before the run: largest difference in H_hollow between new and the first old, at depths behind the face, at least 40 dB under the strongest echo there. The third run shows how far
two identical old runs differ; if that alone misses -40 dB, the tracer's wobble is the floor and new passes only if it is within 1 dB of it.
It also prints wall seconds per stage, processor seconds and new kernel builds, which says what limits a window."""
import os, sys, time, glob, json, runpy, shutil, tempfile, subprocess, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
C0 = 299792458.0


def against(a, b, dist, df=8e6):
    """dB: largest |b - a| over the strongest |a|, both as range profiles, at path lengths 1 to 22 m beyond the house face (the profile repeats every 37.5 m)"""
    n = 4096; w = np.hanning(a.shape[-1]); pa, pd = (np.fft.ifft(x * w, n, axis=-1) for x in (a, b - a))
    rel = np.mod(np.arange(n) * C0 / (n * df) - 2 * dist, C0 / df); j = (rel >= 1) & (rel <= 22)
    return 20 * np.log10(np.abs(pd[..., j]).max() / np.abs(pa[..., j]).max() + 1e-30)


def dry():
    r = np.random.default_rng(1); a = (r.normal(size=(4, 2, 401)) + 1j * r.normal(size=(4, 2, 401))).astype(np.complex64)
    assert against(a, a, 21.8) < -200 and abs(against(a, a * 1.01, 21.8) + 40) < .1
    print("dry ok: equal runs pass, a 1 % change reads -40 dB. Nothing was traced.")


T = collections.defaultdict(float)


def timed(mod, name, label):
    f = getattr(mod, name)
    def g(*a, **k):
        t = time.perf_counter()
        try: return f(*a, **k)
        finally: T[label] += time.perf_counter() - t
    setattr(mod, name, g)


def one(villa, side, n, new, folder):
    """one window in a process of its own: patches, then claude_far_windows.py unchanged"""
    os.environ.update({k: os.environ.get(k, v) for k, v in dict(AIM="0.9", EVEN="0.8,0.5", UNION="2", SEED="42", ROWS="2.3,2.8", NEON_RAYS="8000000", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MPLCONFIGDIR="/tmp").items()})
    os.environ["WIN_DIR"] = folder; os.environ.pop("VTAG", None)
    import drjit as dr, sionna.rt as rt, fast_sum, seams, short_edges, small_faces, hollow, hollow_rims
    timed(rt, "load_scene", "load scene"); timed(rt.PathSolver, "__call__", "trace (PathSolver)"); timed(rt.Paths, "cir", "copy strengths off the card")
    for mod, name, label in ((fast_sum, "drop_repeats", "drop repeats of two turns"), (fast_sum, "keep_first", "drop copies"), (seams, "apply", "seams"), (short_edges, "apply", "short edges"),
                             (small_faces, "apply", "small faces"), (hollow, "sums", "hollow sum (kept)")):
        timed(mod, name, label)
    if new == "1":
        def skip(a, tau, f, fc, pair, tone_sums):
            u = np.unique(pair); return u, np.zeros((len(u), a.shape[1], len(f)), np.complex128)
        hollow_rims.edge_tones = skip
    timed(hollow_rims, "edge_tones", "solid sum (thrown away)")
    dr.set_flag(dr.JitFlag.KernelHistory, True); sys.argv = ["claude_far_windows.py", villa, side, str(n)]; w, c = time.perf_counter(), time.process_time()
    runpy.run_path(os.path.join(HERE, "claude_far_windows.py"), run_name="card")
    w, c = time.perf_counter() - w, time.process_time() - c; H = dr.kernel_history()
    built = sum(1 for k in H if not k.get("cache_hit", True) and not k.get("cache_disk", False)); card = sum(k.get("execution_time", 0.0) for k in H) / 1e3
    json.dump(dict(w=w, c=c, built=built, card=card, t=dict(T)), open(os.path.join(folder, "stats.json"), "w"))


def main(villa, side, n):
    out, stats = {}, {}; root = tempfile.mkdtemp(prefix="lynx_win_")
    for tag, new in (("old", "0"), ("new", "1"), ("old2", "0")):
        d = os.path.join(root, tag); os.makedirs(d)
        subprocess.run([sys.executable, "-u", os.path.abspath(__file__), "one", villa, side, str(n), new, d], check=True)
        files = glob.glob(os.path.join(d, "*", "w*.npz")); assert len(files) == 1, ("no window saved", files); out[tag] = dict(np.load(files[0])); stats[tag] = json.load(open(os.path.join(d, "stats.json")))
    shutil.rmtree(root, True)
    for tag, q in stats.items():
        print(f"{tag:5s} {q['w']:6.1f} s wall, {q['c']:6.1f} s processor, {q['card']:6.1f} s of kernels on the card, {q['built']} kernels built | " + ", ".join(f"{k} {v:.1f}" for k, v in sorted(q['t'].items(), key=lambda z: -z[1])))
    a, dist = out["old"]["hh"], float(-out["old"]["tx"][0][1])
    d, floor = against(a, out["new"]["hh"], dist), against(a, out["old2"]["hh"], dist); ok = d <= -40 or d <= floor + 1
    gain = stats["old2"]["w"] / stats["new"]["w"]; cpu = stats["old2"]["c"] - stats["new"]["c"]
    print(f"difference new - old {d:.1f} dB, old again - old {floor:.1f} dB, pass line -40 dB: {'PASS' if ok else 'FAIL'} | one window {stats['old2']['w']:.1f} -> {stats['new']['w']:.1f} s ({gain:.2f} times), processor {cpu:.1f} s less")


if __name__ == "__main__":
    if sys.argv[1:] == ["dry"]: dry()
    elif sys.argv[1:2] == ["one"]: one(*sys.argv[2:7])
    else: main(*(sys.argv[1:4] if len(sys.argv) > 3 else ("G502", "front", "20")))
