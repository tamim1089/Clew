"""Check the one-way trace cache in sim/lab/point_bodies.py with a stub tracer: run twice under a separate output tag;
the second run must load both traces without tracing and give identical output. Run: .venv/bin/python tools/cache_test_point_bodies.py"""
import os, sys, numpy as np
os.environ.update(NOPEOPLE="1", OUT_TAG="_cachetest", HOUSE_TAG="_house")   # the existing two-row house file
sys.path.insert(0, "/home/hex/Clew/sim"); sys.path.insert(0, "/home/hex/Clew/sim/lab")
import point_bodies as PB
calls = []
def stub(xml, objs, src, pos, shifts=None):
    calls.append(len(src)); k = 1 if shifts is None else len(shifts)
    rng = np.random.default_rng(len(src)); return (rng.standard_normal((k, len(src), len(pos), len(PB.W.FREQS))) * 1e-6).astype(np.complex64), 0
PB.one_way = stub
PB.run(); first = list(calls); h1 = np.load(os.path.join(PB.W.DATA, "walk_B_bnd_cachetest.npz"))["Hbody"]
PB.run(); h2 = np.load(os.path.join(PB.W.DATA, "walk_B_bnd_cachetest.npz"))["Hbody"]
print("traces on run 1:", first, " extra traces on run 2:", calls[len(first):], " outputs equal:", np.array_equal(h1, h2))
import glob
for f in glob.glob(os.path.join(PB.W.DATA, "*cachetest*")):   # remove only this test's own files
    os.remove(f)
