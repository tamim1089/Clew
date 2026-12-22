"""sim/lab/claude_far_card.py (same arguments, same ROWS) in the low band, 1.0 to 2.0 GHz. Simulated.
sim/walk_hollow.py and sim/hollow.py are patched in memory only (the change of docs/debate/agents/otter/lowband.diff), so no file and no default changes.
An import hook is used because neon_hood_test.py reloads walk_hollow, and a reload would bring the file's own band back. The hollow table name carries the band.
  ROWS="2.3,2.8" NEON_RAYS=8000000 python3 -u sim/lab/otter_far_low.py G502 west 20 far20_pole      -> raw_hollow_G502_west_far20_pole_lb.npz
DRY=1: no trace; prints the band and the table name, solves the table into $OTTER_TABLES and prints what the block walls take."""
import os, sys, runpy, importlib.abc, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); SIM = os.path.dirname(HERE)
os.environ.setdefault("F0", "1.0e9"); os.environ.setdefault("F1", "2.0e9")
PATCH = {
    "walk_hollow": [("F0, F1, NF = 1.6e9, 4.8e9, 401", 'F0, F1, NF = float(os.environ["F0"]), float(os.environ["F1"]), 401'),
                    ("\nFC = 3.2e9\n", '\nFC = float(os.environ.get("FC", (F0 + F1) / 2)); print(f"otter band patch: {F0 / 1e9:g} to {F1 / 1e9:g} GHz, FC {FC / 1e9:g} GHz", flush=True)\n')],
    "hollow": [('file = os.path.join(W.DATA, f"hollow_{villa}_{MODE}.npz");', 'band = "" if (f[0], f[-1]) == (1.6e9, 4.8e9) else f"_{f[0] / 1e9:g}-{f[-1] / 1e9:g}GHz"; file = os.path.join(W.DATA, f"hollow_{villa}_{MODE}{band}.npz");')]}


class Patched(importlib.abc.MetaPathFinder, importlib.abc.SourceLoader):
    """SourceLoader without path_stats: nothing is read from or written to __pycache__"""
    def find_spec(self, name, path=None, target=None):
        return importlib.util.spec_from_file_location(name, os.path.join(SIM, name + ".py"), loader=self) if name in PATCH else None

    def get_filename(self, name):
        return os.path.join(SIM, name + ".py")

    def get_data(self, path):
        s = open(path).read()
        for a, b in PATCH[os.path.basename(path)[:-3]]:
            assert s.count(a) == 1, (path, a); s = s.replace(a, b)
        return s.encode()


assert not set(PATCH) & set(sys.modules); sys.meta_path.insert(0, Patched())
sys.argv = [os.path.join(HERE, "claude_far_card.py")] + sys.argv[1:4] + [sys.argv[4] + "_lb"]
runpy.run_path(sys.argv[0], run_name="__main__")

if os.environ.get("DRY") == "1":
    import numpy as np
    os.environ.update(HOLLOW="1", EDGE_MIX="2")
    import walk_hollow as K; importlib.reload(K)
    import hollow
    assert K.F0 == float(os.environ["F0"]) and K.FREQS[-1] == float(os.environ["F1"])
    K.DATA = os.environ["OTTER_TABLES"]; before = set(os.listdir(K.DATA)); Q = hollow.ratios(K)
    print("table:", sorted(set(os.listdir(K.DATA)) - before) or "already there", "| tones", len(K.FREQS), f"step {(K.FREQS[1] - K.FREQS[0]) / 1e6:g} MHz")
    for kind, name in (("in", "inner wall"), ("out", "house outer wall"), ("bnd", "garden wall")):
        T, R = Q[kind][3], Q[kind][2]
        print(f"{name:16s} two passages take " + ", ".join(f"{-10 * np.log10(np.mean(abs(T[:, a // 2]) ** 4)):5.1f} dB at {a} deg" for a in (0, 20)) + f" | echo {10 * np.log10(np.mean(abs(R[:, 0]) ** 2)):5.1f} dB")
