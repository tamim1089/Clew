"""Echo level per (standing place, person) by inner walls crossed, in the later saved runs (8 million rays, ray share on; still before the edge repair). Breathing, rescaled to 60 s. Usage: python sim/lab/ant_later.py DIR"""
import sys, json, glob; sys.path[:0] = ["sim", "sim/lab"]; import numpy as np, villa_gen as G
src = open("sim/lab/bee_tracks.py").read(); exec(src[src.index("def inner"):src.index("def path")])
out = [[], [], [], []]
for f in sorted(glob.glob(f"{sys.argv[1]}/check_*.jsonl")):
    for l in open(f):
        d = json.loads(l); v = G.make(int(d["villa"][1:])); D = v["OUT"]["depth"]; S = segs(inner(v), D, D); dist = json.loads(d["switches"])["dist"]; own = np.array(d["own"])
        stops = [(s, float(q)) for s, L, n in (("front", 15., 9), ("back", 15., 9), ("west", D, 7), ("east", D, 7)) for q in np.linspace(1.2, L - 1.2, n)]
        for j, p in enumerate(d["people"]):
            for i, (s, q) in enumerate(stops):
                c = np.array(dict(front=(q, -dist[s]), back=(q, D + dist[s]), west=(-dist[s], q), east=(15 + dist[s], q))[s]); k = min(int(sum(cross(np.array(p)[None], c[None], [w])[0] for w in S)), 3); out[k].append(own[j, i] * 60 / d["T"])
for k, x in enumerate(out):
    if x: print(f"{k} walls: n {len(x)}, median {10 * np.log10(np.median(x) + 1e-12):.0f} dB, 75th {10 * np.log10(np.percentile(x, 75) + 1e-12):.0f} dB")
