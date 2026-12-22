"""Ends with 1 unless every small scan copy named carries the settings that count. Usage: python lines4_echo_marks.py <folder> G503_west ..."""
import os, sys, numpy as np
WANT = dict(rays="8000000", spec_table="268435456", tx_per_trace="1", s_fix="1", edge_mix="2", joints="1", rim_pairs="1", edge_tones="1", hollow_rims="1", short_bounces="1"); bad = 0
if os.environ.get("NOHOLLOW") == "1": WANT["hollow_rims"] = "0"      # a look traced with HOLLOW=0 has no H_hollow, so that repair is off; H is not touched by it
for n in sys.argv[2:]:
    q = np.load(f"{sys.argv[1]}/{n}.npz"); wrong = [f"{k} {q[k] if k in q else 'MISSING'}" for k, v in WANT.items() if k not in q or str(q[k]) != v]
    if "pass 0.8" not in str(q["ray_share"]): wrong.append(f"ray_share {q['ray_share']}")
    if "paths_wanted" not in q: wrong.append("paths_wanted MISSING")
    else:
        w = q["paths_wanted"].reshape(-1, 2); full = sum(w[i, 0] >= w[i, 1] and not (i + 1 < len(w) and w[i + 1, 1] > w[i, 1]) for i in range(len(w))); wrong += [f"{full} windows with a full path list"] if full else []
    if n.endswith("_boom") and wrong == ["tx_per_trace MISSING"]:
        # Lead, 2026-12-22 12:48: front scans were traced with one sender per trace (walk_hollow.py line 321 has 1 as default, tools/colab/jobs.py line 6 sets 1, colab_scan.py leaves it), only walk_hollow.py's save line lacks the label. Accepted without it only if every other mark is right AND the newest verdict in SCAN_CHECK_VERDICTS.txt exists and is not FAULTY.
        t = open(f"{sys.argv[1]}/SCAN_CHECK_VERDICTS.txt").read().split("== "); t = [b for b in t if f" {n}.npz " in b.split("\n")[0] + " "]; wrong = ["tx_per_trace MISSING and no scan check verdict"] if not t else [f"tx_per_trace MISSING and scan check says: {l.strip()}" for l in t[-1].split("\n") if "FAULTY" in l]
        if not wrong: print(n, "label tx_per_trace missing, accepted by the lead's rule")
    print(n, "marks fine" if not wrong else "REFUSED: " + ", ".join(wrong)); bad |= bool(wrong)
sys.exit(int(bad))
