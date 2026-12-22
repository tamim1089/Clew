"""Add corner images from several antenna angles: pauli_sum.py <out tag> <tag> <tag> ...   (echo and noise-only images alike)"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np, oneside as O
out, tags = sys.argv[1], sys.argv[2:]
for n in ("", "_noise"):
    D = [np.load(os.path.join(O.DATA, f"pauli_{t}{n}.npz")) for t in tags]
    assert all(np.array_equal(d["ys"], D[0]["ys"]) and np.array_equal(d["xs"], D[0]["xs"]) for d in D), "images on different grids"
    np.savez(os.path.join(O.DATA, f"pauli_{out}{n}.npz"), dbl=sum(d["dbl"] for d in D), odd=sum(d["odd"] for d in D), xs=D[0]["xs"], ys=D[0]["ys"])
print("summed", tags, "->", out)
