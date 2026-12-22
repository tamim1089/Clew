"""Writes sim/walk_hollow.py and sim/lab/around_hollow.py from the present sim/walk.py and sim/lab/around.py plus the few lines for H_hollow. Run it again after every change of the originals; it stops if a place is not found exactly once."""
import os; R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def make(src, dst, edits):
    s = open(os.path.join(R, src)).read()
    for a, b in edits: assert s.count(a) == 1, (src, s.count(a), a[:70]); s = s.replace(a, b)
    open(os.path.join(R, dst), "w").write(s); print("wrote", dst)
A = "H[rows[u], cols[u]] = h\n"; B = "    H = np.zeros((nrx, ntx, npol, NF), np.complex64)\n"; C = "        H[i, j] += leakage[:, None, :]\n"; D = "    n_paths = int(m.sum())\n"
J = "    return np.concatenate([h for h, _ in q], 1), sum(n for _, n in q)\n"; K_ = "q.append(patient(run_window, scene_xml, objs, txw[i:i + k], rxw, depth, rays)); "; M = "pairs_H.append(H[i, j]); pairs_tx.append(t[:3]); pairs_rx.append(r[:3])\n"; N_ = "    np.savez(out, H=(np.array(pairs_H)"
make("sim/walk.py", "sim/walk_hollow.py", [("k = TX_PER_TRACE or len(txw); q = []\n", "k = TX_PER_TRACE or len(txw); q = []; two = []; global H_HOLLOW\n"), (K_, K_ + "two.append(H_HOLLOW); "), (J, "    H_HOLLOW = None if two[0] is None else np.concatenate(two, 1)      # joined along the senders, as H\n" + J),
    ("    pairs_H, pairs_tx, pairs_rx = [], [], []\n", "    pairs_H, pairs_tx, pairs_rx = [], [], []; pairs_2 = []\n"), (M, M + "                    if H_HOLLOW is not None: pairs_2.append(H_HOLLOW[i, j])\n"),
    (N_, "    more = {}\n    if pairs_2: import hollow; more = dict(H_hollow=(np.array(pairs_2) * ELEMENT_SCALE).astype(np.complex64), hollow=json.dumps(hollow._T.get('info', {})), hollow_table=hollow.MODE)\n" + N_.replace("out, H=", "out, **more, H=")),
    ("def run_window(", "H_HOLLOW = None\n\n\ndef run_window("), (B, B + '    global H_HOLLOW; H2 = np.zeros_like(H) if os.environ.get("HOLLOW") == "1" else None\n'),
    (A, A + '        if os.environ.get("HOLLOW") == "1":                   # the same rays with hollow blocks (sim/hollow.py); H is not touched\n            import hollow\n            u, h = hollow.sums(sys.modules[__name__], sc, objs, scene_xml, n, a[i, j, :, k], tau[i, j, k] + dtau[i, j, k], inter[:, i, j, k], objects[:, i, j, k], verts[:, i, j, k], np.asarray([p[:3] for p in txw], float)[j]); H2[rows[u], cols[u]] = h\n'),
    (C, C + "        if H2 is not None: H2[i, j] += leakage[:, None, :]\n"), (D, D + "    H_HOLLOW = None if H2 is None else H2[:, :, 0] if npol == 1 else H2      # read by the caller right after run_window\n")])
E = "        for a in np.arange(-1.5, end, WIN):\n"; F = "H.append(h_[i, j]); T.append(p); R.append(q)"; G = '    np.savez(out + ".tmp.npz", H='
make("sim/lab/around.py", "sim/lab/around_hollow.py", [("import walk as K", "import walk_hollow as K"), ("H, T, R = [], [], [];", "H, T, R = [], [], []; HH = [];"),
    (E, E + '            if os.environ.get("ONLYX") and not float(os.environ["ONLYX"].split(",")[0]) <= a < float(os.environ["ONLYX"].split(",")[1]): continue      # short test run\n'), (F, F + "; HH += [K.H_HOLLOW[i, j]] if K.H_HOLLOW is not None else []"),
    (G, "    more = {}\n    if HH: import hollow, json; more = dict(H_hollow=(np.array(HH) * K.ELEMENT_SCALE).astype(np.complex64), hollow=json.dumps(hollow._T.get('info', {})), hollow_table=hollow.MODE); print('hollow', hollow.COUNT, 'paths wanted at most', max(p[0] for p in K.PATH_COUNT))\n    np.savez(out + \".tmp.npz\", **more, H=")])
