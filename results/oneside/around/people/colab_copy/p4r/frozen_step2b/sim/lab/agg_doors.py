import json,collections,sys
R=collections.defaultdict(list)
for l in open(sys.argv[1]): r=json.loads(l); R[(r["SUP"],r["T"])].append(r)
for k in sorted(R):
    t={q:sum(r[q] for r in R[k]) for q in ("doors","found","shut","shut_found","open_found","marks","wrong","open_marks","open_wrong")}; print(f"SUP {k[0]} T {k[1]}: {len(R[k])} villas, open {t['open_found']}/{t['doors']-t['shut']}, shut {t['shut_found']}/{t['shut']}, marks {t['marks']} wrong {t['wrong']} | marked open {t['open_marks']} wrong {t['open_wrong']}")
