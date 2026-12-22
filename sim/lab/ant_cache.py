"""Cache the plan-fit evidence maps of plan_library.py (raw, four sides) for one villa. Usage: VILLA=G502 python sim/lab/ant_cache.py OUTDIR"""
import os, sys, pickle; sys.path[:0] = ["sim", "sim/lab"]
out = sys.argv[1]; src = open("sim/lab/plan_library.py").read(); ns = {"__name__": "pl"}
exec(src.split('show("raw, four sides", R)')[0] + 'show("raw, four sides", R)', ns)
pickle.dump(dict(R=ns["R"], true=ns["true"], C=ns["C"], place=None, Dp=ns["Dp"], dO=ns["dO"], dI=ns["dI"], DG=ns["DG"], doors={s: None for s in ns["R"]}, P={s: (float(ns["place"][s](0.0)), float(ns["place"][s](1.0))) for s in ns["R"]}), open(f"{out}/ant_{ns['v']}.pkl", "wb"))
