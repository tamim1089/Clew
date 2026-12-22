"""around.py with sim/lab/edge_full.py in place of sim/edge_fix.py, for one check; nothing else changes. Set EDGE_FIX=2 so that the file says which formula it holds. Simulated.
Usage: EDGE_FIX=2 OUTX=_full VILLA=G501 HARD=1 python around_full.py trace west"""
import sys, os, runpy, importlib.util
from importlib.abc import MetaPathFinder
assert os.environ.get("EDGE_FIX") == "2"; HERE = os.path.dirname(os.path.abspath(__file__))
class Swap(MetaPathFinder):
    def find_spec(self, name, path=None, target=None):
        if name == "edge_fix": print("edge formula: full weights", flush=True); return importlib.util.spec_from_file_location("edge_fix", os.path.join(HERE, "edge_full.py"))
sys.meta_path.insert(0, Swap()); sys.argv = [os.path.join(HERE, "around.py")] + sys.argv[1:]; runpy.run_path(sys.argv[0], run_name="__main__")
