"""Import guard: after `import use` the names below always come from sim/wide/, whatever the order of sys.path (some modules put sim/ in front again). An original that is loaded already stops the run."""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); NAMES = {f[:-3] for f in os.listdir(HERE) if f.endswith(".py")} - {"use", "build", "check"}
class Finder:
    @staticmethod
    def find_spec(name, path=None, target=None): return importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py")) if name in NAMES else None
for n in NAMES:
    m = sys.modules.get(n); assert m is None or os.path.dirname(os.path.abspath(m.__file__)) == HERE, f"{n} was loaded from {m.__file__} before the wide copy"
if not any(getattr(q, "__name__", "") == "Finder" for q in sys.meta_path): sys.meta_path.insert(0, Finder)
for p in (os.path.join(os.path.dirname(HERE), "lab"), os.path.dirname(HERE)):
    if p not in sys.path: sys.path.insert(1, p)
