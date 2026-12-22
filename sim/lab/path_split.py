"""One real scan window with four antenna heights: time, memory and result with 1, 2 or 4 senders per trace. Simulated.
Usage: VILLA=G501 SIDE=back HARD=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 RAYS=4000000 RAY_PASS=0.8 python sim/lab/path_split.py <x> <senders per trace> <windows>"""
import os, sys, time, subprocess, threading; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import numpy as np, walk as W, around as A
if __name__ == "__main__":
    x0, k, n = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); side = os.environ["SIDE"]; os.environ["VILLA"] += f"_split_{k}_{os.getpid()}"; W.YAW_DEG = A.YAW[side]; xml, objs = W.build("A_bnd"); W.TX_PER_TRACE = k; T = []; R = []
    M, end = [], []
    def look():
        while not end:
            for l in subprocess.run("nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader,nounits", shell=True, capture_output=True, text=True).stdout.splitlines():
                if l.startswith(f"{os.getpid()},"): M.append(int(l.split(",")[1]))
            time.sleep(.25)
    threading.Thread(target=look, daemon=True).start()
    for w in range(n):
        x = x0 + .4 * w; Z = (2.0, 2.3, 2.9, 3.2); t = [(x, -A.DIST, z) for z in Z]; r = [(a, -A.DIST, z) for z in Z for a in np.arange(x - W.PANEL_W + .025, x + W.PANEL_W, W.RX_DX)]; s = time.time()
        R.append(np.asarray(W.run_split(xml, objs, [(*q, "p") for q in A.to_house(side, t)], [(*q, "p") for q in A.to_house(side, r)], 8, int(os.environ["RAYS"]))[0])); T.append(time.time() - s)
    end.append(1); m = max(M + [0])
    f = f"/content/captest_split_{k}.npy"; np.save(f, np.array(R)); print(f"{k} senders per trace, {len(r)} receivers: {[round(q, 1) for q in T]} s per window, most memory {m} MB, wanted and room {W.PATH_COUNT}", flush=True)
    if k != 1 and os.path.exists("/content/captest_split_1.npy"): a = np.load("/content/captest_split_1.npy"); print(f"difference to 1 sender per trace: {20 * np.log10(np.linalg.norm(a - np.array(R)) / np.linalg.norm(a)):.1f} dB of the whole signal")
