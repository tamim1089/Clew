"""The same scan as neon_hood_test.py, on the same villa with its inner walls (grp "in", all floors) and their door leaves taken out. Everything else stays, also the things that hung on those walls. Simulated.
Card:  python3 -u sim/lab/crane_empty_card.py G501 west 1.0 40 d100_noinner_fb40 no_ext_bound
Dry:   python  sim/lab/crane_empty_card.py dry G501 G503      (no tracing: prints what is taken out and builds the scene meshes)"""
import os, sys, importlib, runpy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
real_reload = importlib.reload

def strip(V):
    gone = [w for w in V.WALLS if w.get("grp") == "in"]
    leaves = {f"door_{w['name']}_{k}" for w in gone for k in range(len(w["doors"]))}
    out = [f["name"] for f in V.FURNITURE if f["name"] in leaves]
    V.WALLS[:] = [w for w in V.WALLS if w.get("grp") != "in"]
    V.FURNITURE[:] = [f for f in V.FURNITURE if f["name"] not in leaves]
    V.STRIPPED = ([w["name"] for w in gone], out)

def reload(m):   # neon_hood_test reloads villa before it builds, so the walls come out right after each reload
    m = real_reload(m)
    if m.__name__ == "villa":
        strip(m)
        print(f"crane_empty: took out {len(m.STRIPPED[0])} inner walls and {len(m.STRIPPED[1])} door leaves; walls left {[w['name'] for w in m.WALLS]}", flush=True)
    return m
importlib.reload = reload

if sys.argv[1] == "dry":
    for h in sys.argv[2:]:
        os.environ.update(VILLA=h, HARD="1", SIDE="west", HOLLOW="1", DIFFRACTION="1")
        import villa as V; V = importlib.reload(V)
        assert V.STRIPPED[0] and not any(w.get("grp") == "in" for w in V.WALLS)
        print(h, "taken out:", V.STRIPPED[0]); print(h, "door leaves out:", V.STRIPPED[1], "| things kept:", len(V.FURNITURE))
        import walk_hollow as K; K = real_reload(K)
        V.BEHIND[:] = []; V.FURNITURE[:] = [f for f in V.FURNITURE if f["cls"] not in ("gate", "car")]      # as mode no_ext_bound does
        os.environ["VILLA"] = f"{h}_craneempty_dry"; _, objs = K.build("A_nob"); os.environ["VILLA"] = h
        print(h, "scene walls:", sorted(n for n in objs if n.startswith(("wall_", "rc_", "win_"))), "| door leaves in scene:", sum(n.startswith("furn_door_") for n in objs), "| any inner-wall group:", any(o.get("grp") == "in" for o in objs.values()), flush=True)
else:
    runpy.run_path(os.path.join(HERE, "neon_hood_test.py"), run_name="__main__")
