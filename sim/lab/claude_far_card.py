"""Scan of a villa from 20 m outside its garden wall (order of the owner, 2026-12-22 22:52). For the card. Simulated.
Same code as neon_hood_test.py with three changes: the garden walls and gates stay and the neighbours and the parked car go (mode far), the antenna heights come from ROWS, and the quick profile is skipped (it was made for 1 m).
  ROWS="2.3,2.8" NEON_RAYS=8000000 python3 -u sim/lab/claude_far_card.py G502 west 20 far20_pole
  -> /content/neon_out/raw_hollow_G502_west_far20_pole.npz, dist = metres to the house wall
NOINNER=1 builds the same house without its inner walls (both floors; furniture, stairs and outer walls stay). Any line the rule then draws is false.
Heights: 2.3,2.8 a man with a pole looking over the 2 m garden wall; 1.2,1.5 through the garden wall; 4.5,6.0 a drone."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
villa, side, off, tag = sys.argv[1:5]; rows = tuple(float(z) for z in os.environ.get("ROWS", "2.3,2.8").split(","))
os.environ.update(VILLA=villa, HARD="1", SIDE=side); import villa as V
gap = V.GAPS[side]; dist = round(float(off) + gap, 3); print(f"{villa} {side}: garden {gap} m deep, garden wall {V.BOUNDARY_H} m high, antennas {dist} m from the house at {rows} m", flush=True)
if os.environ.get("NOINNER") == "1":
    n = len(V.WALLS); V.WALLS[:] = [w for w in V.WALLS if w.get("grp") != "in"]; print(f"NOINNER: {n - len(V.WALLS)} inner walls left out, kept {[w['name'] for w in V.WALLS]}", flush=True); assert len(V.WALLS) == 4 and tag.endswith("_noin")
s = open(os.path.join(HERE, "neon_hood_test.py")).read()
def put(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
put('    else:\n        case_name = "A_bnd"\n', '    elif mode == "far":\n        V.BEHIND[:] = [w for w in V.BEHIND if w["name"].startswith("plot_")]; V.FURNITURE[:] = [f for f in V.FURNITURE if f["cls"] != "car"]; case_name = "A_bnd"; print("kept outside:", [w["name"] for w in V.BEHIND], flush=True)\n    else:\n        case_name = "A_bnd"\n')
put("    from scan_small import profile, EDGES\n", "    EDGES = np.zeros(2); profile = lambda *a: [np.zeros(1)] * 4\n")
put("**K.rim_marks(), H_hollow=H_arr", "**K.rim_marks(), diffraction=K.DIFFRACTION, spec_table=K.SPEC_TABLE, paths_wanted=np.array(K.PATH_COUNT), ray_pass=os.environ.get('RAY_PASS', ''), H_hollow=H_arr")
s = s.split('if __name__ == "__main__":')[0]; g = dict(__name__="far", __file__=os.path.join(HERE, "neon_hood_test.py")); exec(compile(s, "neon_hood_test_far", "exec"), g)
if os.environ.get("DRY") != "1": g["trace_hood_side"](villa, side, dist, 40.0, rays=int(os.environ.get("NEON_RAYS", "8000000")), rows_list=(rows,), tag_extra=tag, mode="far")
