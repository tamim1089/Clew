"""How many echo paths does a scan find for a given number of rays and a given share of rays that go through a wall? Simulated.
A path is a fixed thing of the house: its strength does not depend on the rays. So runs differ only in which paths they find, and the union of all runs is the yardstick (it can still miss paths).
Usage: VILLA=G501 SIDE=back HARD=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 python sim/lab/pass_share.py <x,x> <z> <share:million rays:depth:seed> ...     one run at a time, each share in its own process
       python sim/lab/pass_share.py table <file.pkl> ..."""
import os, sys, time, pickle, subprocess, collections; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import numpy as np
OUT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "results/oneside/around/stand/pass")

def one(xs, z, share, mill, depth, seed):
    import villa as V, walk as W, around as A, seams
    side = os.environ["SIDE"]; name = os.environ["VILLA"]; os.environ["VILLA"] += f"_pass_{side}_{share}_{mill}_{depth}_{seed}"; W.YAW_DEG = A.YAW[side]; xml, objs = W.build("A_bnd"); keep = {}; ap = seams.apply
    def spy(a, inter, verts, objects, tau, valid, xml_, sc, names):
        a = ap(a, inter, verts, objects, tau, valid, xml_, sc, names); keep.update(a=a, I=inter, O=objects, tau=tau, ok=valid, n={o.object_id: k for k, o in sc.objects.items()}); return a
    seams.apply = spy; R = {}
    for x in xs:
        t, r = A.to_house(side, [(x, -A.DIST, z)]), A.to_house(side, [(x + .025, -A.DIST, z + .3)]); s = time.time()
        W.run_window(xml, objs, [(*q, "p") for q in t], [(*q, "p") for q in r], depth, int(mill * 1e6)); s = time.time() - s
        a = np.abs(keep["a"]).max(-2).reshape(-1); I = keep["I"].reshape(len(keep["I"]), -1); O = keep["O"].reshape(len(I), -1).astype(np.int64); tau = keep["tau"].reshape(-1); ok = keep["ok"].reshape(-1) & (a > 0); P = {}
        for i in np.flatnonzero(ok):
            hit = [(int(I[d, i]), keep["n"].get(int(O[d, i]), "?")) for d in range(len(I)) if I[d, i] in (1, 2, 4, 8)]
            P[(tuple(hit), round(float(tau[i]) * 1e9, 2))] = float(a[i])
        R[x] = dict(P=P, s=s)
    os.makedirs(OUT, exist_ok=True); f = os.path.join(OUT, f"{name}_{side}_{share}_{mill}_{depth}_{seed}.pkl"); pickle.dump(dict(R=R, share=share, mill=mill, depth=depth, seed=seed, dist=A.DIST, z=z), open(f, "wb")); print(f, {x: (len(R[x]["P"]), round(R[x]["s"], 1)) for x in R}, flush=True)

def table(files):
    D = [pickle.load(open(f, "rb")) for f in files]; xs = list(D[0]["R"]); U = {x: {} for x in xs}
    for q in D:
        for x in xs: U[x].update(q["R"][x]["P"])
    groups = collections.OrderedDict()
    for key, name in ((lambda h: True, "all"), *(((lambda h, n=n: len([1 for k, _ in h if k == 4]) == n and len(h) - n == 1), f"1 echo, {n} walls passed") for n in (0, 2, 4, 6, 8, 10)), *(((lambda h, n=n: len([1 for k, _ in h if k == 4]) in (n, n + 1) and len(h) > n + 1 and len([1 for k, _ in h if k != 4]) == 2), f"2 echoes, {n}-{n+1} passed") for n in (0, 2, 4, 6))): groups[name] = key
    print("Share of the known echo power each run finds, dB (0 = all of it), mean of the places; [paths in the union]"); print(" " * 26 + "".join(f"{q['share']}@{q['mill']:g}M d{q['depth']} s{q['seed']}".rjust(19) for q in D)); print("seconds per place".ljust(26) + "".join(f"{np.mean([q['R'][x]['s'] for x in xs]):19.1f}" for q in D))
    for name, key in groups.items():
        row = []
        for q in D:
            v = [10 * np.log10(max(sum(a * a for k, a in q["R"][x]["P"].items() if key(k[0])), 1e-30) / max(sum(a * a for k, a in U[x].items() if key(k[0])), 1e-30)) for x in xs if any(key(k[0]) for k in U[x])]; row.append(np.mean(v) if v else np.nan)
        print(name.ljust(20) + f"[{sum(key(k[0]) for x in xs for k in U[x])}]".rjust(6) + "".join(f"{v:19.2f}" for v in row))

if __name__ == "__main__":
    if sys.argv[1] == "table": table(sys.argv[2:])
    elif sys.argv[1] == "one": one([float(q) for q in sys.argv[2].split(",")], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7]))
    else:
        for c in sys.argv[3:]:
            p, m, d, s = c.split(":"); subprocess.run([sys.executable, "-W", "ignore", __file__, "one", sys.argv[1], sys.argv[2], p, m, d, s], env=dict(os.environ, RAY_PASS=p, SEED=s))
