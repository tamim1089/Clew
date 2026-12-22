"""Flat against weighted people detector. Usage: python agg_w.py <files .w10 or .w31> [height cut, dB]"""
import sys, json, collections, numpy as np
cut = float(sys.argv[-1]) if sys.argv[-1].replace(".", "").replace("-", "").isdigit() else 1.0; R = [json.loads(l) for f in sys.argv[1:] if not f.replace(".", "").replace("-", "").isdigit() for l in open(f) if l.startswith("{")]
near = lambda a, b: np.hypot(a[0] - b[0], a[1] - b[1]) <= 1
for w in sorted({r["wg"] for r in R}):
    q = [r for r in R if r["wg"] == w]; n = sum(len(r["people"]) for r in q); body = sum(any(near(f, p) for f in r["found"]) for r in q for p in r["people"]); who = sum(any(near(f, p) and f[4] >= cut for f in r["found"]) for r in q for p in r["people"])
    false = sum(f[4] >= cut and not any(near(f, p) for p in r["people"] + [r["cat"]]) for r in q for f in r["found"]); ghost = sum(f[4] < cut and not any(near(f, p) for p in r["people"] + [r["cat"]]) for r in q for f in r["found"]); cat = sum(any(near(f, r["cat"]) and f[4] >= cut for f in r["found"]) for r in q if r["cat"][0] > 0); cats = sum(r["cat"][0] > 0 for r in q); seen = sum(any(near(f, r["cat"]) for f in r["found"]) for r in q if r["cat"][0] > 0)
    lv = sorted(l for r in q for l in r["level"]); miss = [l for l in lv if l < 0]
    print(f"{'flat    ' if w == 0 else 'weighted'} ({w:.0f}): {len(q)} houses, bodies seen {body}/{n}, called person {who}/{n}, false people {false}, other false marks {ghost}, cat seen {seen}/{cats}, cat called person {cat}/{cats} | missed people are under the limit by {[round(-m, 1) for m in miss]} dB")
