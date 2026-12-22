"""Gate checks for the one-side plan (concepts_brief.md, milestones M0 to M6).

Each check reads one result file in results/oneside/ and prints "<GATE> verified"
only when the requirement written in GATES_oneside.md is met. Thresholds live here
and in the brief; never loosen one to make a gate pass.
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results", "oneside")
NIST_DB = {2.0: 11.3, 3.0: 15.0, 5.0: 14.9}   # 203 mm hollow block, one way, NIST IR 6055 fit (source); in-band points


def load(name):
    p = os.path.join(RES, name)
    if not os.path.exists(p):
        sys.exit(f"missing {p}")
    return json.load(open(p))


def wall_matches_nist(d):
    return all(abs(float(d[str(f)]) - ref) <= 2.0 for f, ref in NIST_DB.items())


def m0_wall():
    return wall_matches_nist(load("m0_wall.json")["loss_db_one_way"])   # {"2.0": dB, "3.0": dB, "5.0": dB}


def m0_scene():
    d = load("m0_scene.json")
    return d["furniture"] >= 12 and d["people"] >= 2 and d["boundary_wall"] and d["one_side_pairs"] > 0


def m1_baseline():
    d = load("m1_baseline.json")
    if not (d.get("walking_path") and d.get("one_side")):   # a baseline from the old truck rows does not count
        return False
    need = ("found", "ghost", "wall_err_m")
    return all(isinstance(d[k][f], (int, float)) for k in ("with_boundary", "no_boundary") for f in need)


def m1b():
    d = load("m1b.json")   # coherent peak loss with the ruler-corrected path against the true path
    return d["sway_cm"] >= 5 and d["window"] and d["column"] and d["boundary_wall"] and d["peak_loss_db"] < 3.0


def m2():
    d = load("m2.json")
    return d["edge_diffraction"] and d["ghost"] < 0.10 and d["perp_found_or_implied"] >= 0.50


def m3():
    d = load("m3.json")
    return (d["n_villas_held_out"] >= 20 and d["shown"] >= 0.80 and d["ghost"] < 0.10
            and d["facing_err_m"] < 0.05 and d["inferred_correct"] >= 0.80)


def m4():
    d = load("m4.json")
    return (d["hit_0p5m"] >= 0.95 and d["human_animal_object_right"] >= 0.90
            and d["false_alarm_empty"] <= 0.05 and d["floor_right"] >= 0.95)


def m5():
    d = load("m5.json")
    return d["detected_0p5m_objects"] >= 0.70 and d["metal_flag_right"] >= 0.90 and d["class_right"] >= 0.60


def m6():
    return load("m6.json")["update_s_p95"] <= 2.0


CHECKS = {"m0-wall": m0_wall, "m0-scene": m0_scene, "m1": m1_baseline, "m1b": m1b,
          "m2": m2, "m3": m3, "m4": m4, "m5": m5, "m6": m6}


def selftest():
    # positive control: NIST's own values pass; negative control: our old solid slab (13, 17, 25 dB) fails in band
    assert wall_matches_nist({"2.0": 11.3, "3.0": 15.0, "5.0": 14.9})
    assert not wall_matches_nist({"2.0": 13.0, "3.0": 17.0, "5.0": 25.0})
    assert set(CHECKS) == {"m0-wall", "m0-scene", "m1", "m1b", "m2", "m3", "m4", "m5", "m6"}
    print("selftest ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["selftest"]:
        selftest(); sys.exit(0)
    gate = sys.argv[1]
    ok = CHECKS[gate]()
    print(f"{gate.upper()} verified" if ok else f"{gate.upper()} not met")
    sys.exit(0 if ok else 1)
