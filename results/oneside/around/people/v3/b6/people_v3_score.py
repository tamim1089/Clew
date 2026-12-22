"""Count people, false people, cats. Simulated. Usage: python people_v3_score.py <files .jsonl> [HK=h_sum|h_coh|old] [CUT=1]   (env)   prints one line per kind (alone / house) and the ghosts with WHO=1"""
import sys, json, os, collections, numpy as np
HK, CUT = os.environ.get("HK", "old"), float(os.environ.get("CUT", 1)); near = lambda a, b: np.hypot(a[0] - b[0], a[1] - b[1]) <= 1


def called(r): return [(f, (f[4] if HK == "old" else i[HK]) >= CUT, i) for f, i in zip(r["found"], r.get("info") or [{}] * len(r["found"]))]


def count(R):
    c = collections.Counter()
    for r in R:
        q = called(r); real = r["people"]; cat = r["cat"]; c["houses"] += 1; c["people"] += len(real)
        for p in real: c["seen"] += any(near(f, p) for f, _, _ in q); c["found"] += any(near(f, p) and t for f, t, _ in q)
        far = [t for f, t, _ in q if not any(near(f, p) for p in real + [cat])]; c["false"] += sum(far); c["other"] += len(far) - sum(far)
        if cat[0] > 0: c["cats"] += 1; c["catseen"] += any(near(f, cat) for f, _, _ in q); c["cat_person"] += any(near(f, cat) and t for f, t, _ in q)
        c["shoe_person"] += any(near(f, r["shoe"]) and t and not any(near(f, p) for p in real + [cat]) for f, t, _ in q)
    return c


if __name__ == "__main__":
    for f in sys.argv[1:]:
        R = [json.loads(l) for l in open(f)]; c = count(R); n = max(c["people"], 1)
        print(f"{os.path.basename(f):22s} houses {c['houses']:3d} seen {c['seen']}/{n} ({c['seen'] / n:.2f}) called person {c['found']} ({c['found'] / n:.2f}) false people {c['false']} other false {c['other']} cat seen {c['catseen']}/{c['cats']} cat person {c['cat_person']} shoe person {c['shoe_person']}")
        if os.environ.get("WHO"):
            for r in R:
                for (g, t, i) in called(r):
                    if not any(near(g, p) for p in r["people"] + [r["cat"]]): print("  draw", r["draw"], "GHOST" if t else "low", g, "people", r["people"], "lev", r["level"], "\n     ev  ", i["ev"], "\n     from", i.get("from"), "\n     own ", r.get("own"))
