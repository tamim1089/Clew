"""Crow: inner doors drawn open (no leaf box) in G501 to G505. Read from the simulator's house plans."""
import sys, os, importlib; sys.path[:0] = ["sim", "sim/lab"]
os.environ.update(HARD="1", SIDE="west", VILLA="G502")
import villa as V
for h in ("G501", "G502", "G503", "G504", "G505"):
    os.environ["VILLA"] = h; importlib.reload(V)
    have = {f.get("name") for f in V.FURNITURE if f.get("cls") == "door"}
    doors = [(w["z"][0] < 1, "door_%s_%d" % (w["name"], k)) for w in V.WALLS if w.get("grp") == "in" for k, _ in enumerate(w["doors"])]
    op = [g for g, n in doors if n not in have]
    print(f"{h}: {len(doors)} inner doors, {len(op)} open, {sum(op)} of them on the ground floor")
