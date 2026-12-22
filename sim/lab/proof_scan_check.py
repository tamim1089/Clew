"""Which repair marks does a scan file carry, and do they say the repair was on? Reads raw scans (H), small copies (S)
and members of .tgz bundles. A missing mark counts as a fault, because the file cannot say whether the repair ran.
This reads marks only. It does not prove the repair worked; scan_check.py looks at echoes.
Usage: python sim/lab/proof_scan_check.py FILE.npz|BUNDLE.tgz ... [--rays 8000000] [--quiet]
Exit 1 if any scan has a missing or wrong mark."""
import io, sys, tarfile
import numpy as np

# mark: (test on the value as text or array, what a fault means)
def one(q, k): return str(np.asarray(q[k]).item())
RULES = {
    "rays":          (lambda q, a: int(one(q, "rays")) >= a.rays,              "fewer rays than asked"),
    "paths_wanted":  (lambda q, a: paths_ok(q["paths_wanted"]),                "a window filled its path list"),
    "spec_table":    (lambda q, a: int(one(q, "spec_table")) >= 2 ** 28,       "duplicate table too small"),
    "s_fix":         (lambda q, a: one(q, "s_fix") in ("1", "True"),           "edge distance fault"),
    "edge_fix":      (lambda q, a: one(q, "edge_fix") in ("1", "True"),        "edge sign fault, edges about 24 dB too strong"),
    "edge_mix":      (lambda q, a: one(q, "edge_mix") == "2",                  "thin sheet edge fault"),
    "joints":        (lambda q, a: one(q, "joints") == "1",                    "pane and door joint fault"),
    "rim_pairs":     (lambda q, a: one(q, "rim_pairs") == "1",                 "box corner rim fault"),
    "edge_tones":    (lambda q, a: one(q, "edge_tones") == "1",                "edge value at one tone only"),
    "short_bounces": (lambda q, a: one(q, "short_bounces") == "1",             "short corner bounces dropped"),
    "seams":         (lambda q, a: one(q, "seams") in ("1", "True"),           "false seam edges"),
    "ray_share":     (lambda q, a: one(q, "ray_share").split()[0] == "1",      "rays not shared equally behind walls"),
    "diffraction":   (lambda q, a: one(q, "diffraction") in ("True", "1"),     "diffraction off"),
}


def paths_ok(w):
    w = np.asarray(w, float)
    return w.ndim == 2 and w.shape[-1] == 2 and len(w) and bool((w[:, 0] < w[:, 1]).all())


def scans(path):
    if path.endswith((".tgz", ".tar.gz")):
        with tarfile.open(path, "r|gz") as t:
            for m in t:
                if m.name.endswith(".npz"):
                    yield f"{path}:{m.name}", np.load(io.BytesIO(t.extractfile(m).read()), allow_pickle=False)
    else:
        yield path, np.load(path, allow_pickle=False)


def check(q, a):
    keys = set(q.files)
    if not ({"H", "S", "H_hollow"} & keys):
        return None
    kind = "small copy" if "S" in keys else "raw"
    absent = [k for k in RULES if k not in keys]
    wrong = []
    for k, (test, why) in RULES.items():
        if k in keys:
            try:
                ok = test(q, a)
            except Exception as e:                       # a mark in a form this reader does not know
                ok, why = False, f"unreadable ({e.__class__.__name__})"
            if not ok:
                wrong.append(f"{k}={np.asarray(q[k]).ravel()[:3].tolist()} ({why})")
    hollow = bool({"H_hollow", "hollow"} & keys)
    if hollow:
        if "hollow_rims" not in keys: absent.append("hollow_rims")
        elif one(q, "hollow_rims") != "1": wrong.append(f"hollow_rims={one(q, 'hollow_rims')} (hollow block edges as reflections)")
    return kind, hollow, absent, wrong


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(); p.add_argument("files", nargs="+"); p.add_argument("--rays", type=int, default=8_000_000); p.add_argument("--quiet", action="store_true"); a = p.parse_args()
    n = bad = 0; tally = {}
    for f in a.files:
        for name, q in scans(f):
            r = check(q, a)
            if r is None:
                continue
            kind, hollow, absent, wrong = r; n += 1
            for k in absent: tally[k] = tally.get(k, 0) + 1
            if absent or wrong:
                bad += 1
                print(f"{name} [{kind}{', hollow' if hollow else ''}]" + (f" ABSENT: {' '.join(absent)}" if absent else "") + (f" WRONG: {'; '.join(wrong)}" if wrong else ""))
            elif not a.quiet:
                print(f"{name} [{kind}{', hollow' if hollow else ''}] all marks present and on")
    print(f"{n} scans, {n - bad} with every mark present and on, {bad} not" + (f" | absent marks: {tally}" if tally else ""))
    sys.exit(1 if bad or not n else 0)
