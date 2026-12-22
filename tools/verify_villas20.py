"""Gate checks for GATES_villas20.md. Each mode prints its success line only when every number passes, else exits 1.
Usage: python tools/verify_villas20.py complete|facing|ghosts|allwall|wrongwalls|corners|table|selftest"""
import os, sys, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V20 = os.path.join(ROOT, "results", "oneside", "villas20"); CP = os.path.join(ROOT, "results", "oneside", "corner_pole")
N = range(1, 21)


def need(ok, why):
    if not ok:
        print("FAIL:", why); sys.exit(1)


def load(lab=""):
    miss = [f"G{n}{lab}" for n in N if not os.path.exists(os.path.join(V20, f"sep_G{n}{lab}.json"))]
    need(not miss, f"no score for {', '.join(miss)}")
    out = [json.load(open(os.path.join(V20, f"sep_G{n}{lab}.json"))) for n in N]
    for n, d in zip(N, out):                                    # share shown, counted again from the wall list
        W = [w for f in d["detail"].values() for w in f["walls"]]
        need(d["villa"] == f"G{n}", f"file sep_G{n}{lab}.json holds villa {d['villa']}")
        need(W and all(0 <= w["shown"] <= w["steps"] for w in W), f"G{n}: more wall shown than exists")
        s = sum(w["shown"] for w in W) / sum(w["steps"] for w in W)
        need(abs(s - d["facing_shown"]) <= 0.001, f"G{n}: saved {d['facing_shown']}, counted {s:.3f}")
    return out


def mean(D, k):
    return sum(d[k] for d in D) / len(D)


def corner_share(d):
    """Side-wall length found and false, counted again on a 1 cm grid from the drawn and true walls."""
    cm = lambda a, b: set(range(round(a * 100), round(b * 100)))
    true = [(x, cm(a, b)) for x, a, b in d["truth"]]; hit = [set() for _ in true]; false = drawn = 0
    for x, a, b in d["side_walls"]:
        c = cm(a, b); ok = set()
        for h, (xt, s) in zip(hit, true):
            if abs(xt - x) <= 0.15:
                h |= c & s; ok |= c & s
        false += len(c - ok); drawn += len(c)
    return sum(map(len, hit)) / sum(len(s) for _, s in true), (false / drawn if drawn else 1.0)


def main(mode):
    if mode == "selftest":
        t = dict(truth=[[6.0, 0.0, 4.0]], side_walls=[[6.1, 0.0, 4.0]])
        need(corner_share(t) == (1.0, 0.0), "perfect side wall"); t["side_walls"] = [[6.3, 0.0, 4.0]]
        need(corner_share(t) == (0.0, 1.0), "side wall 0.3 m off"); t["side_walls"] = []
        need(corner_share(t) == (0.0, 1.0), "nothing drawn"); print("SELFTEST OK")
    elif mode == "corners":
        for v in "AB":
            p = os.path.join(CP, f"pole_new_{v}.json"); need(os.path.exists(p), f"no corner result for {v}")
            f, g = corner_share(json.load(open(p))); print(f"villa {v}: side walls found {f:.2f}, false {g:.2f}")
            need(f > 0.5 and g < 0.5, f"villa {v} misses the mark")
        print("CORNERS PASS")
    else:
        D = load()
        if mode == "complete":
            load("_wrong"); print("VILLAS20 COMPLETE")
        elif mode == "facing":
            k = sum(d["facing_shown"] >= 0.80 for d in D); print(f"{k} of 20 villas at 80% or more, mean {mean(D, 'facing_shown'):.3f}")
            need(k >= 16, "fewer than 16"); print("FACING WALLS PASS")
        elif mode == "ghosts":
            k = sum(d["ghost"] < 0.10 for d in D); print(f"{k} of 20 villas under 10%, mean {mean(D, 'ghost'):.3f}")
            need(k >= 16, "fewer than 16"); print("GHOSTS PASS")
        elif mode == "allwall":
            m = mean(D, "all_wall_shown"); print(f"mean all wall shown {m:.3f}"); need(m >= 0.80, "under 80%"); print("ALL WALL PASS")
        elif mode == "wrongwalls":
            a, b = mean(D, "facing_shown"), mean(load("_wrong"), "facing_shown"); print(f"mean {a:.3f} with right values, {b:.3f} with wrong")
            need(a - b < 0.10, "drops by 0.10 or more"); print("WRONG WALLS PASS")
        elif mode == "table":
            K = ("facing_shown", "inner_shown", "inner_found", "inner_total", "back_shown", "all_wall_shown", "ghost", "false_walls", "err_m")
            print("villa", *K)
            for d in D:
                print(d["villa"], *[d[k] for k in K])
            print("mean", *[round(mean(D, k), 3) for k in K])
        else:
            need(False, f"unknown mode {mode}")


if __name__ == "__main__":
    main(sys.argv[1])
