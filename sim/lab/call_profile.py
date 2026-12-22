"""Where does the time of one scan window go? Python profile of run_split for a real window (72 receivers, 4 senders). Simulated.
Usage: VILLA=G501 SIDE=back HARD=1 ... python sim/lab/call_profile.py"""
import os, sys, time, cProfile, pstats; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import numpy as np, walk_hollow as W, around as A
side = os.environ["SIDE"]; os.environ["VILLA"] += f"_prof_{os.getpid()}"; W.YAW_DEG = A.YAW[side]; xml, objs = W.build("A_bnd"); Z = (2.0, 2.3, 2.9, 3.2)
def window(x):
    t = [(x, -A.DIST, z) for z in Z]; r = [(a, -A.DIST, z) for z in Z for a in np.arange(x - .425, x + .45, W.RX_DX)]; return W.run_split(xml, objs, [(*q, "p") for q in A.to_house(side, t)], [(*q, "p") for q in A.to_house(side, r)], 8, int(os.environ["RAYS"]))
s = time.time(); window(5.1); print(f"first window {time.time() - s:.1f} s (compiles)"); p = cProfile.Profile(); s = time.time(); p.enable(); window(5.5); window(5.9); p.disable(); print(f"two more windows {time.time() - s:.1f} s, {W.PATH_COUNT[-1]}")
q = pstats.Stats(p); q.sort_stats("cumulative").print_stats(45); q.sort_stats("tottime").print_stats(22)
