"""sim/lab/claude_far_card.py (same arguments, same ROWS) with finer tones: 801 tones, 4 MHz apart, so echoes repeat every 37.5 m instead of 18.7 m. Simulated.
Why: from 20 m outside the garden wall the far garden wall, the garden wall and the house face bounce back 19.57 m deep, which the 8 MHz steps fold onto 0.83 m inside the house.
Patched in memory only, as in otter_far_low.py. The hollow table name carries the tone count.
  ROWS="2.3,2.8" NEON_RAYS=8000000 python3 -u sim/lab/claude_far_fine.py G502 west 20 far20_pole      -> raw_hollow_G502_west_far20_pole_fine.npz"""
import os, sys, runpy, importlib.abc, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); SIM = os.path.dirname(HERE); os.environ.setdefault("NF", "801")
PATCH = {"walk_hollow": [("F0, F1, NF = 1.6e9, 4.8e9, 401", 'F0, F1, NF = 1.6e9, 4.8e9, int(os.environ["NF"]); print("tones:", NF, flush=True)')],
         "hollow": [('file = os.path.join(W.DATA, f"hollow_{villa}_{MODE}.npz");', 'file = os.path.join(W.DATA, f"hollow_{villa}_{MODE}_{len(f)}t.npz");')]}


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
sys.argv = [os.path.join(HERE, "claude_far_card.py")] + sys.argv[1:4] + [sys.argv[4] + "_fine"]
runpy.run_path(sys.argv[0], run_name="__main__")
if os.environ.get("DRY") == "1":
    os.environ.update(HOLLOW="1", EDGE_MIX="2"); import walk_hollow as K, importlib; importlib.reload(K); import hollow, inspect
    assert len(K.FREQS) == int(os.environ["NF"]) and K.FREQS[0] == 1.6e9 and K.FREQS[-1] == 4.8e9; print("step MHz", (K.FREQS[1] - K.FREQS[0]) / 1e6)
