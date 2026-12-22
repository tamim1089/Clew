"""How much of a scan window is compiling and how much is tracing on the card? Dr.Jit kernel history of real windows (72 receivers, 4 senders). Simulated.
Usage: VILLA=G501 SIDE=back HARD=1 ... python sim/lab/compile_time.py"""
import os, sys, time, collections; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import numpy as np, drjit as dr, walk_hollow as W, around as A
side = os.environ["SIDE"]; os.environ["VILLA"] += f"_comp_{os.getpid()}"; W.YAW_DEG = A.YAW[side]; xml, objs = W.build("A_bnd"); Z = (2.0, 2.3, 2.9, 3.2); seen = collections.Counter()
def window(x):
    t = [(x, -A.DIST, z) for z in Z]; r = [(a, -A.DIST, z) for z in Z for a in np.arange(x - .425, x + .45, W.RX_DX)]; return W.run_split(xml, objs, [(*q, "p") for q in A.to_house(side, t)], [(*q, "p") for q in A.to_house(side, r)], 8, int(os.environ["RAYS"]))
dr.set_flag(dr.JitFlag.KernelHistory, True)
for x in (5.1, 5.5, 5.9):
    dr.kernel_history_clear(); s = time.time(); window(x); s = time.time() - s; h = dr.kernel_history(); j = [k for k in h if k["type"] == dr.KernelType.JIT]
    g = lambda L, n: sum(float(k.get(n, 0) or 0) for k in L) / 1000; new = [k for k in j if not k["cache_hit"]]; mem = [k for k in j if k["cache_hit"]]
    print(f"x {x}: {s:.1f} s wall | {len(j)} programs, {len(new)} not in memory ({sum(bool(k.get('cache_disk')) for k in new)} from disk) | writing {g(j, 'codegen_time'):.1f} s, compiling {g(j, 'backend_time'):.1f} s, on the card {g(h, 'execution_time'):.1f} s")
    for k in sorted(j, key=lambda k: -float(k.get("backend_time", 0) or 0))[:4]: print(f"    hash {str(k['hash'])[:14]} ops {k.get('operation_count')} hit {k['cache_hit']} disk {k.get('cache_disk')} compile {float(k.get('backend_time', 0) or 0) / 1000:.2f} s run {float(k['execution_time']) / 1000:.2f} s, seen before {seen[k['hash']]}")
    for k in j: seen[k["hash"]] += 1
