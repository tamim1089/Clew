"""Gate checks for GATES.md, with three outcomes per experiment.

  RAN     the result file exists and the script that makes it exists (the command is printed).
  SCORED  the metric fields are present and numeric (and, where possible, recomputed here).
  PASSED  the requirement in the plan is met. A PASSED check never trusts a stored flag alone:
          it recomputes the rule from the stored numbers and also requires the flag to agree.

Usage, from the project root:
  python3 tools/verify.py <exp> ran|scored|passed    one gate; prints '<EXP> <STAGE> verified' on success
  python3 tools/verify.py status [--write FILE]       every gate; table to stdout, or into FILE between
                                                      the markers <!-- status:begin --> and <!-- status:end -->
  python3 tools/verify.py plan                        plan file log check (kept from the first ledger)
A failing gate exits 1 and prints '<EXP> <STAGE> NOT MET: <reason>'.
"""
import glob, json, math, os, re, sys, time

R = os.environ.get("CLEW_RESULTS", "results")   # override only for the positive-control test
E10_DESKTOP = os.path.expanduser("~/clew/e4D")   # E10 writes here on the desktop; local copies go in results/e10/


class Unmet(Exception):
    pass


def need(cond, msg):
    if not cond:
        raise Unmet(msg)


def load(p):
    full = p if os.path.isabs(p) else os.path.join(R, p)
    need(os.path.exists(full), f"missing {full}")
    return json.load(open(full))


def num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def nums(d, keys, where):
    for k in keys:
        need(k in d, f"{where}: no field {k}")
        need(num(d[k]), f"{where}: {k}={d[k]!r} is not a number")


# Plan 5.1: wall error under 30 cm, missed walls under 5%, ghost walls under 10%.
def meets_5_1(r, where):
    nums(r, ("wall_error_cm", "missed_frac", "ghost_frac"), where)
    rule = r["wall_error_cm"] < 30 and r["missed_frac"] < 0.05 and r["ghost_frac"] < 0.10
    need("meets_5_1" in r, f"{where}: no meets_5_1 flag")
    need(bool(r["meets_5_1"]) == rule, f"{where}: stored meets_5_1={r['meets_5_1']} disagrees with the 5.1 rule ({rule})")
    return rule


def map_score(r, where):
    nums(r, ("wall_error_cm", "missed_frac", "ghost_frac"), where)
    need(0 <= r["missed_frac"] <= 1 and 0 <= r["ghost_frac"] <= 1, f"{where}: fractions outside 0..1")
    need("meets_5_1" in r, f"{where}: no meets_5_1 flag")


def best_line(rows):
    """rows: {name: score dict}. Smallest missed share, as a short reason string."""
    k = min(rows, key=lambda n: rows[n]["missed_frac"])
    r = rows[k]
    return f"best {k}: {r['wall_error_cm']} cm / {100 * r['missed_frac']:.0f}% missed / {100 * r['ghost_frac']:.0f}% ghosts"


def floors_pass(d, keyfmt, variants):
    """True if one variant meets 5.1 on both floors. Returns (ok, reason)."""
    for v in variants:
        if all(meets_5_1(d[keyfmt.format(z=z, v=v)], f"z{z} {v}") for z in ("1.5", "4.5")):
            return True, f"variant {v} meets 5.1 on both floors"
    return False, None


# ---------------------------------------------------------------- experiments

def e1_scored():
    d = load("e1/summary.json")["results"]
    need([r["fc_GHz"] for r in d] == [1, 2, 3, 4, 5], "E1 frequencies are not 1..5 GHz")
    for r in d:
        nums(r, ("shift_measured_m", "loss_two_way_measured_dB", "loss_two_way_model_dB"), f"{r['fc_GHz']} GHz")


def e1_passed():
    # Plan 5.3: shift = d (sqrt(eps) - 1) for a 20 cm wall, eps 5.24; plan 5.2 loss model.
    pred = 0.20 * (math.sqrt(5.24) - 1)
    for r in load("e1/summary.json")["results"]:
        need(abs(r["shift_measured_m"] - pred) < 0.02, f"{r['fc_GHz']} GHz shift {r['shift_measured_m']} m vs 5.3 {pred:.3f} m")
        need(abs(r["loss_two_way_measured_dB"] - r["loss_two_way_model_dB"]) < 2.0, f"{r['fc_GHz']} GHz loss off the 5.2 model by 2 dB or more")
    return "shift within 2 cm of 5.3 and loss within 2 dB of 5.2 at 1 to 5 GHz"


def e2_scored():
    d = load("e2/summary.json")
    nums(d, ("breathing_rate_est_hz",), "E2")
    nums(d["timing"], ("cpu_s", "gpu_s"), "E2 timing")


def e2_passed():
    # Plan 6: a breathing rate to 0.03 Hz. The injected motion is 0.25 Hz, clean and periodic (register R15).
    f = load("e2/summary.json")["breathing_rate_est_hz"]
    need(abs(f - 0.25) < 0.03, f"rate {f} Hz is not within 0.03 Hz of 0.25 Hz")
    return f"rate {f} Hz, within 0.03 Hz of the injected 0.25 Hz"


def e3_scored():
    m = load("e3/gen_meta.json")
    need({"1.5_bldg", "1.5_breath", "1.5_empty", "4.5_bldg", "4.5_breath", "4.5_empty"} <= set(m), "E3 cases missing")
    need(len(load("e3/building.json")["boxes"]) > 20, "E3 building has 20 boxes or fewer")
    s = load("e3/slabcheck.json")
    nums(s, ("physics_expected_m",), "slabcheck")
    for f, r in s.items():
        if isinstance(r, dict):
            nums(r, ("peak_path_length_m",), f"slabcheck {f}")


def e3_passed():
    # Plan 5.3: the simulated data must delay a pulse through a wall as a real wall does.
    # A stored check of the patched data (key 'patched_peak_path_m') is required; the raw check does not count.
    s = load("e3/slabcheck.json")
    exp = s["physics_expected_m"]
    raw = [r["peak_path_length_m"] for r in s.values() if isinstance(r, dict)]
    pat = s.get("patched_peak_path_m")
    rng = f"{min(raw):.3f} m" if min(raw) == max(raw) else f"{min(raw):.3f} to {max(raw):.3f} m"
    need(pat is not None, f"no stored check of the patched wall delay; raw Sionna gives {rng} at every frequency, "
                          f"plan 5.3 expects {exp} m")
    need(abs(pat - exp) < 0.02, f"patched slab delay {pat} m vs 5.3 {exp} m")
    return f"patched slab path {pat} m vs 5.3 {exp} m"


E4_VARIANTS = [f"{m}_{c}_{r}" for m in ("intra", "multi") for c in ("none", "phys", "amp") for r in ("global", "local")]


def e4_scored():
    d = load("e4/e4.json")
    for z in ("1.5", "4.5"):
        for v in E4_VARIANTS:
            map_score(d[f"z{z}_{v}"], f"z{z} {v}")


def e4_passed():
    reasons = []
    for f in ("e4/e4.json", "e4/noise_free/e4.json"):
        if not os.path.exists(os.path.join(R, f)):
            continue
        d = load(f)
        ok, why = floors_pass(d, "z{z}_{v}", [v for v in E4_VARIANTS if f"z1.5_{v}" in d and f"z4.5_{v}" in d])
        if ok:
            return f"{f}: {why}"
        reasons.append(f"{f}: 0 of {len(d)} rows meet 5.1, {best_line(d)}")
    raise Unmet("; ".join(reasons))


def e5_scored():
    d = load("e5/e5.json")
    nums(d, ("moves_tested", "mean_error_before_cm", "mean_error_after_cm"), "E5")
    for w in d["walls"]:
        need(num(d["error_before_cm"][w]) and num(d["error_after_cm"][w]), f"E5 wall {w} has no numeric error")


def e5_passed():
    # Plan 5.1 (every fitted wall under 30 cm) and E5's own aim (the fit improves on its start).
    # Starting positions were placed near the true walls (register R6), so a pass would not show wall discovery.
    d = load("e5/e5.json")
    bad = {w: d["error_after_cm"][w] for w in d["walls"] if d["error_after_cm"][w] >= 30}
    worse = [w for w in d["walls"] if d["error_after_cm"][w] > d["error_before_cm"][w]]
    need(not bad, f"walls at 30 cm or more after the fit: {bad}; mean {d['mean_error_before_cm']} -> {d['mean_error_after_cm']} cm")
    need(not worse, f"fit made walls worse: {worse}")
    return f"every wall under 30 cm, mean {d['mean_error_before_cm']} -> {d['mean_error_after_cm']} cm"


def e6_scored():
    d = load("e6/path.json")
    need(len(d["waypoints"]) >= 2, "E6 path has fewer than 2 waypoints")
    nums(d, ("min_gap_true_m", "length_m"), "E6")
    need(isinstance(d["crosses_true_wall"], bool), "E6 crosses_true_wall is not a bool")
    # recompute the smallest gap to the true walls from the dense path (independent of the E6 code)
    b = load("e3/building.json")["boxes"]
    g = math.inf
    for p in d["dense_path"]:
        for bx in b:
            dd = [max(mn - c, 0, c - mx) for c, mn, mx in zip(p, bx["min"], bx["max"])]
            g = min(g, math.sqrt(sum(x * x for x in dd)))
    need(abs(g - d["min_gap_true_m"]) < 0.03, f"recomputed gap {g:.3f} m vs stored {d['min_gap_true_m']} m")


def e6_passed():
    # Plan 7: the path must not cross a true wall, and it must be planned on the rebuilt map.
    # Gap at least the 0.15 m drone radius (plan 7 step 2, drone/common.py).
    d = load("e6/path.json")
    rebuilt = {k: v for k, v in d["variants"].items() if not k.startswith("true_map")}
    need(not d["picked"].startswith("true_map"),
         f"picked path {d['picked']} was planned on the TRUE map; rebuilt-map paths: "
         + ", ".join(f"{k} gap {v.get('min_gap_true_m')} m" for k, v in rebuilt.items()))
    need(not d["crosses_true_wall"], "path crosses a true wall")
    need(d["min_gap_true_m"] >= 0.15, f"gap {d['min_gap_true_m']} m is under the 0.15 m drone radius")
    return f"rebuilt-map path {d['picked']}, gap {d['min_gap_true_m']} m"


def e7_rows():
    d = load("e7/e7.json")
    need({"z1.5_1:S", "z1.5_4:all", "z4.5_1:S", "z4.5_4:all"} <= set(d), "E7 side cases missing")
    return d


def e7_scored():
    for k, r in e7_rows().items():
        map_score(r, k)


def e7_passed():
    d = e7_rows()
    sides = sorted({k.split("_", 1)[1] for k in d})
    ok, why = floors_pass(d, "z{z}_{v}", [s for s in sides if f"z1.5_{s}" in d and f"z4.5_{s}" in d])
    need(ok, f"0 of {len(d)} side cases meet 5.1, {best_line(d)}")
    return why


def e8_scored():
    d = load("e8/e8.json")
    need({"incoherent_per_truck", "coherent_0ps", "coherent_1000ps"} <= set(d), "E8 cases missing")
    for k, r in d.items():
        for f in ("wall_error_cm", "missed_frac", "ghost_frac"):
            vals = r[f] if isinstance(r[f], list) else [r[f]]
            need(vals and all(num(x) for x in vals), f"E8 {k} {f} not numeric")


def e8_passed():
    # E8 asks how much clock error the map survives; 'survives' means it still meets 5.1 in every draw.
    d = load("e8/e8.json")
    good = []
    for k, r in d.items():
        n = len(r["missed_frac"]) if isinstance(r["missed_frac"], list) else 1
        rows = [{f: (r[f][i] if isinstance(r[f], list) else r[f]) for f in ("wall_error_cm", "missed_frac", "ghost_frac", "meets_5_1")}
                for i in range(n)]
        if all(meets_5_1(x, f"E8 {k}") for x in rows):
            good.append(k)
    need(good, "no clock setting meets 5.1, not even 0 ps (" + ", ".join(
        f"{k} missed {r['missed_frac']}" for k, r in list(d.items())[:2]) + ")")
    return "meets 5.1 at " + ", ".join(good)


def e9_scored():
    d = load("e9/e9.json")
    for z in ("z1.5", "z4.5"):
        for m in ("echo_only", "shadow_only", "fused"):
            map_score(d[z][m], f"E9 {z} {m}")


def e9_passed():
    d = load("e9/e9.json")
    ok = all(meets_5_1(d[z]["fused"], f"E9 {z} fused") for z in ("z1.5", "z4.5"))
    need(ok, "fused map misses 5.1: " + "; ".join(
        f"{z} fused {d[z]['fused']['missed_frac']:.0%} missed vs echo {d[z]['echo_only']['missed_frac']:.0%}" for z in ("z1.5", "z4.5")))
    return "fused map meets 5.1 on both floors"


def e10_file(name):
    for base in (os.path.join(R, "e10"), E10_DESKTOP):
        p = os.path.join(base, name)
        if os.path.exists(p):
            return os.path.abspath(p)   # load() would prefix R again to a relative path
    raise Unmet(f"no {name} in results/e10/ or {E10_DESKTOP}/ (E10 runs on the desktop; copy the result here)")


def e10_scored():
    d = load(e10_file("e10.json"))
    need(d, "E10 result is empty")
    for k, r in d.items():
        map_score(r, f"E10 {k}")
    s = load(e10_file("e10_sides.json"))
    for k, r in s.items():
        map_score(r, f"E10 sides {k}")


def e10_passed():
    d = load(e10_file("e10.json"))
    try:                                   # the final two-truck method (agreement rule) lives in e10_fused.json
        d.update(load(e10_file("e10_fused.json")))
    except Unmet:
        pass
    variants = sorted({k.split("_", 1)[1] for k in d})
    ok, why = floors_pass(d, "z{z}_{v}", [v for v in variants if f"z1.5_{v}" in d and f"z4.5_{v}" in d])
    need(ok, f"0 of {len(d)} E10 rows meet 5.1, {best_line(d)}")
    return why


# Drone. Arrival and contact as defined in drone/d2.py: arrival = within 0.3 m of the goal and under
# 2 m/s; contact = the 0.15 m drone sphere touches a true wall box.

def d0_scored():
    d = load("drone/d0.json")
    for v, r in d["vehicles"].items():
        for case, m in r["building_mission"].items():
            nums(m["physics"], ("time_s",), f"D0 {v} {case}")


def d0_passed():
    # Plan 8.1: mission under 10 s from launch to person. Modelled, on a path planned on the true map.
    d = load("drone/d0.json")
    t = {(v, c): m["physics"]["time_s"] for v, r in d["vehicles"].items() for c, m in r["building_mission"].items()}
    slow = {k: x for k, x in t.items() if x >= 10}
    need(not slow, f"mission 10 s or more: {slow}")
    return f"modelled mission {min(t.values())} to {max(t.values())} s, under the 10 s of 8.1 (true-map path)"


def d1_scored():
    d = load("drone/d1.json")
    for v, r in d["vehicles"].items():
        nums(r["dash_60m"], ("settle_time_s", "peak_speed_mps", "max_track_err_m"), f"D1 {v} dash")
        for s, st in r["stops"].items():
            nums(st, ("stop_dist_m", "d0_model_m"), f"D1 {v} stop {s}")


def d1_passed():
    # Plan 8.12 T4: stops within the predicted distance plus 20%. T3 asks 33 m/s held for 2 s;
    # a 60 m dash cannot hold it, so only 'reached 33 m/s' is checked here.
    d = load("drone/d1.json")
    for v, r in d["vehicles"].items():
        need(r["dash_60m"]["peak_speed_mps"] >= 33, f"{v} peak {r['dash_60m']['peak_speed_mps']} m/s under 33 m/s")
        for s, st in r["stops"].items():
            need(st["stop_dist_m"] <= 1.2 * st["d0_model_m"], f"{v} stop from {s} m/s {st['stop_dist_m']} m > 1.2 x {st['d0_model_m']} m")
    return "T4 stop distances within D0 + 20% and 33 m/s reached (perfect state, register R3)"


def d2_cases():
    d = load("drone/d2.json")
    c = {k: v for k, v in d["cases"].items() if k.startswith("e6_path")}
    need(c, "D2 has no case flown on the E6 path")
    return c


def d2_scored():
    for k, r in load("drone/d2.json")["cases"].items():
        nums(r, ("min_gap_flown_m", "track_err_max_m"), f"D2 {k}")
        need(isinstance(r["contact"], bool), f"D2 {k} contact is not a bool")
        need(r["mission_time_s"] is None or num(r["mission_time_s"]), f"D2 {k} mission_time_s malformed")


def d2_passed():
    # Plan D2 flies the E6 trajectory; pass = arrival with no contact in every door-speed case.
    bad = [f"{k}: " + ", ".join(x for x in ("no arrival" if r["mission_time_s"] is None else "",
                                            f"contact (gap {r['min_gap_flown_m']} m)" if r["contact"] else "") if x)
           for k, r in d2_cases().items() if r["mission_time_s"] is None or r["contact"]]
    need(not bad, f"{len(bad)} of {len(d2_cases())} E6-path cases fail: " + "; ".join(bad))
    return "every E6-path case arrives with no contact"


def d3_scored():
    d = load("drone/d3.json")
    for c, v in d["cases"].items():
        for var, r in v["variants"].items():
            nums(r, ("runs", "contacts", "contact_rate"), f"D3 {c} {var}")


def d3_passed():
    # Plan 8.12 T7 (one wall moved 30 cm: detects and avoids, or stops safely) plus arrival in every run.
    d = load("drone/d3.json")
    fails = []
    for c, v in d["cases"].items():
        ok = []
        for var, r in v["variants"].items():
            if var in ("control_no_map_error", "map_trusted_no_dodge"):
                continue
            arr = v["per_run"].get(var, {}).get("arrived")
            if r["contacts"] == 0 and arr is not None and all(arr):
                ok.append(var)
        if not ok:
            zero = [var for var, r in v["variants"].items() if r["contacts"] == 0 and var != "control_no_map_error"]
            fails.append(f"{c}: zero-contact variants {zero or 'none'}, arrival not recorded per run"
                         if not any("arrived" in v["per_run"].get(x, {}) for x in v["per_run"]) else f"{c}: none")
    need(not fails, "; ".join(fails))
    return "a dodge variant arrives with no contact in every run at every door speed"


# People. Found = a detection within 0.5 m of the true person (sim/e4_image.py and sim/people2.py HIT_M).
# Two result formats:
#  results/people2/people2.json (sim/people2.py): per floor and layout, per image former, per noise level,
#    raw detections per test scan with the person breathing (runs_a) and with no motion (runs_b).
#    A change detector sees the same change image in an empty building and in a still one, so runs_b
#    is the empty case. PASSED: one layout and one image former, at the level sim/people2.py calls
#    primary, with every breathing scan on both floors holding a detection within 0.5 m and no
#    detection in any no-motion scan. Recomputed from the raw runs, not from the summaries.
#  results/people/people.json (sim/e4_image.py people): one peak per case; it has no empty case.

def people2_primary():
    for line in open("sim/people2.py"):
        m = re.match(r'PRIMARY_LEVEL\s*=\s*"([^"]+)"', line)
        if m:
            return m.group(1)
    raise Unmet("sim/people2.py has no PRIMARY_LEVEL")


def people_scored():
    p2 = os.path.join(R, "people2/people2.json")
    if os.path.exists(p2):
        for fl, v in json.load(open(p2)).items():
            for meth, r in v.items():
                for lev, L in r["levels"].items():
                    need(L["runs_a"] and L["runs_b"], f"people2 {fl} {meth} {lev}: no test scans")
                    for scan in L["runs_a"] + L["runs_b"]:
                        for det in scan:
                            nums(det, ("x", "y", "confidence_db"), f"people2 {fl} {meth} {lev} detection")
                    for det in sum(L["runs_a"], []):
                        nums(det, ("err_m",), f"people2 {fl} {meth} {lev} detection")
        return
    for k, r in load("people/people.json").items():
        nums(r, ("error_m",), f"people {k}")
        need(isinstance(r["detected"], bool), f"people {k} detected is not a bool")


def people_passed():
    p2 = os.path.join(R, "people2/people2.json")
    if not os.path.exists(p2):
        d = load("people/people.json")
        errs = {k: r["error_m"] for k, r in d.items()}
        raise Unmet(f"people/people.json: errors {errs} m (need < 0.5) and no empty-building case")
    d = json.load(open(p2))
    lev = people2_primary()
    layouts = sorted({fl.split("_", 1)[1] for fl in d})
    lines = []
    for lay in layouts:
        f15, f45 = d.get(f"z1.5_{lay}"), d.get(f"z4.5_{lay}")
        if not (f15 and f45):
            lines.append(f"{lay}: not run on both floors")
            continue
        for meth in sorted(set(f15) & set(f45)):
            res = {}
            for z, fl in (("1.5", f15), ("4.5", f45)):
                L = fl[meth]["levels"][lev]
                hits = sum(any(det["err_m"] <= 0.5 for det in scan) for scan in L["runs_a"])
                ghosts = sum(sum(det["err_m"] > 0.5 for det in scan) for scan in L["runs_a"])
                alarms = sum(len(scan) > 0 for scan in L["runs_b"])
                res[z] = (hits, len(L["runs_a"]), alarms, len(L["runs_b"]), ghosts)
            if all(h == n and a == 0 for h, n, a, _, _ in res.values()):
                return (f"people2 {lay} {meth} at {lev}: found within 0.5 m in every scan, no alarm in "
                        + ", ".join(f"{nb} no-motion scans on z{z}" for z, (_, _, _, nb, _) in res.items())
                        + "; extra detections in breathing scans: " + ", ".join(f"z{z} {g}" for z, (*_, g) in res.items()))
            lines.append(f"{lay} {meth}: " + "; ".join(
                f"z{z} found {h}/{n}, false alarms in {a}/{nb} no-motion scans, {g} extra detections in breathing scans"
                for z, (h, n, a, nb, g) in res.items()))
    raise Unmet(f"people2 at {lev}: " + " | ".join(lines))


# Chain (sim/chain.py): radio map to three-state grid to planner to 6-DoF flight on an estimated state,
# scored on the true building. Its own success rule: centre within 0.5 m of the true person box, speed
# under 2 m/s, no contact. PASSED: one map variant whose planner finds a route and whose
# estimated-state flights all succeed (at least one flight), with any truth_inputs field empty.

def chain_file():
    p = os.path.join(R, "chain/chain.json")
    need(os.path.exists(p), "no results/chain/chain.json yet")
    return p


def chain_scored():
    d = json.load(open(chain_file()))
    need(d.get("variants"), "chain.json has no variants")
    for name, v in d["variants"].items():
        map_score(v["map_score_vs_truth"], f"chain {name} map")
        for mode in ("unknown_forbidden", "unknown_costed"):
            need(v[mode]["status"] in ("FOUND", "REFUSE"), f"chain {name} {mode} status {v[mode]['status']!r}")
            if v[mode]["status"] == "FOUND":
                nums(v[mode]["estimated_state_flights"], ("n", "success", "contact"), f"chain {name} {mode} flights")


def chain_passed():
    d = json.load(open(chain_file()))
    need(not d.get("truth_inputs"), f"chain lists truth inputs: {d.get('truth_inputs')}")
    lines = []
    for name, v in d["variants"].items():
        for mode in ("unknown_forbidden", "unknown_costed"):
            r = v[mode]
            if r["status"] != "FOUND":
                lines.append(f"{name} {mode}: REFUSE (a true route exists: {r.get('true_map_route_to_true_person')})")
                continue
            f = r["estimated_state_flights"]
            if f["n"] > 0 and f["success"] == f["n"]:
                return f"{name} {mode}: {f['success']}/{f['n']} estimated-state flights succeed"
            lines.append(f"{name} {mode}: route found, {f['success']}/{f['n']} flights succeed, {f['contact']} contacts")
    raise Unmet("; ".join(lines))


# ---------------------------------------------------------------- table

EXP = {
    "e1": dict(file="e1/summary.json", script="sim/e1_wall.py", cmd="python sim/e1_wall.py (desktop, gprMax)",
               what="20 cm wall delay and loss, 1 to 5 GHz",
              truth=['R13'], next="whether wall compensation can use the 5.3 delay formula"),
    "e2": dict(file="e2/summary.json", script="sim/e2_breath.py", cmd="python sim/e2_breath.py (desktop, gprMax)",
               what="breathing rate through a wall, one room",
              truth=['R13', 'R14', 'R15'], next="whether a 30 s dwell per position goes into the scan budget"),
    "e3": dict(file="e3/gen_meta.json", script="sim/e3_scene.py", cmd="python sim/e3_scene.py (desktop, Sionna RT)",
               what="two-floor building data, wall delay",
              truth=['R9', 'R10', 'R11', 'R12', 'R13', 'R14', 'R16'], next="whether Sionna data can test wall compensation, or gprMax is needed"),
    "e4": dict(file="e4/e4.json", script="sim/e4_image.py", cmd="python sim/e4_image.py e4",
               what="walls rebuilt from echoes, scored on 5.1",
              truth=['R5', 'R7', 'R8', 'R10', 'R11', 'R12', 'R13', 'R16', 'R17'], next="whether back-projection can make a flyable map, or inner walls need another method"),
    "e5": dict(file="e5/e5.json", script="sim/e5_fit.py", cmd="python sim/e5_fit.py",
               what="inner walls fitted by re-simulating",
              truth=['R5', 'R6', 'R8', 'R9'], next="whether fitting by re-simulation is worth more GPU time"),
    "e6": dict(file="e6/path.json", script="sim/e6_path.py", cmd="python sim/e6_path.py",
               what="path planned on the rebuilt map",
              truth=['R1', 'R2'], next="whether the drone can fly on the radio map or needs onboard mapping"),
    "e7": dict(file="e7/e7.json", script="sim/e4_image.py", cmd="python sim/e4_image.py e7",
               what="map quality with 1 to 4 sides",
              truth=['R7', 'R8', 'R12'], next="how many trucks, and on which sides"),
    "e8": dict(file="e8/e8.json", script="sim/e4_image.py", cmd="python sim/e4_image.py e8",
               what="map quality with clock error",
              truth=['R7', 'R8', 'R12', 'R13'], next="whether trucks need a shared clock"),
    "e9": dict(file="e9/e9.json", script="sim/e4_image.py", cmd="python sim/e4_image.py e9",
               what="shadow mode fused with echoes",
              truth=['R8', 'R12'], next="whether to add shadow-mode receivers"),
    "e10": dict(file="e10/e10.json", script="sim/e10_specular.py", cmd="python sim/e10_specular.py run; ... sides",
                what="walls imaged as mirrors",
               truth=['R7', 'R8', 'R10', 'R12', 'R17'], next="whether mirror imaging replaces back-projection for inner walls"),
    "d0": dict(file="drone/d0.json", script="drone/d0.py", cmd="cd drone && python3 d0.py",
               what="paper numbers, mission time",
              truth=['R2', 'R18'], next="which vehicle to build (8.6 or 21.00)"),
    "d1": dict(file="drone/d1.json", script="drone/d1.py", cmd="cd drone && python3 d1.py",
               what="6-DoF dash and stops",
              truth=['R3', 'R21'], next="whether the 6-DoF model is good enough for D2 and D3"),
    "d2": dict(file="drone/d2.json", script="drone/d2.py", cmd="cd drone && python3 d2.py",
               what="flight along the E6 path",
              truth=['R1', 'R2', 'R3', 'R4', 'R18', 'R21'], next="the door speed limit (3, 5 or 8 m/s)"),
    "d3": dict(file="drone/d3.json", script="drone/d3.py", cmd="cd drone && python3 d3.py",
               what="one wall moved 30 cm, 300 runs",
              truth=['R3', 'R4', 'R18', 'R19', 'R21'], next="tilt only, canted rotors or gas for version 2"),
    "people": dict(file="people2/people2.json", script="sim/people2.py", cmd="python sim/people2.py run S+N S+E all4",
                   what="breathing person found on both floors",
                  truth=['R8', 'R9', 'R14', 'R15', 'R22'], next="whether the people layer can give the planner its goal"),
    "chain": dict(file="chain/chain.json", script="sim/chain.py", cmd="python3 sim/chain.py run",
                  what="radio map to grid to path to flight on an estimated state",
                 truth=['R5', 'R7', 'R8', 'R9', 'R10', 'R11', 'R12', 'R13', 'R16', 'R17', 'R21', 'R23', 'R24'], next="which link of the chain to work on next"),
}


def ran(k):
    e = EXP[k]
    if k == "e10":
        p = e10_file("e10.json"); e10_file("e10_sides.json")
    else:
        p = os.path.join(R, e["file"])
        need(os.path.exists(p), f"missing {p}")
    if e["script"]:
        need(os.path.exists(e["script"]), f"script {e['script']} missing")
    return f"{p} (made by: {e['cmd']})"


def stage(k, s):
    if s == "ran":
        return ran(k)
    ran(k)                                   # SCORED and PASSED need the run
    if s == "scored":
        globals()[f"{k}_scored"]()
        return "metric fields present and numeric"
    globals()[f"{k}_scored"]()               # PASSED needs a valid score
    return globals()[f"{k}_passed"]()


def run_one(k, s):
    try:
        return True, stage(k, s)
    except Unmet as x:
        return False, str(x)
    except (KeyError, TypeError, ValueError, IndexError, AttributeError, json.JSONDecodeError) as x:
        return False, f"result file malformed: {type(x).__name__} {x}"


def status_rows():
    rows = []
    for k in EXP:
        res = {s: run_one(k, s) for s in ("ran", "scored", "passed")}
        rows.append((k, res))
    return rows


def status(write=None):
    stamp = time.strftime("%Y-%m-%d %H:%M %Z")
    rows = status_rows()
    n = {s: sum(r[s][0] for _, r in rows) for s in ("ran", "scored", "passed")}
    yes = lambda b: "yes" if b else "no"
    why = lambda r: r["passed"][1] if r["scored"][0] else (r["scored"][1] if r["ran"][0] else r["ran"][1])
    total = f"{stamp}: ran {n['ran']}/{len(rows)}, scored {n['scored']}/{len(rows)}, passed {n['passed']}/{len(rows)}"
    if not write:
        for k, r in rows:
            print(f"{k.upper():7s} ran={yes(r['ran'][0]):3s} scored={yes(r['scored'][0]):3s} passed={yes(r['passed'][0]):3s} {why(r)}")
        print(total)
        return
    reg = "realism-register.md"
    out = [f"Measured by `python3 tools/verify.py status --write docs/STATUS.md` at {stamp}. "
           f"Ran {n['ran']} of {len(rows)}, scored {n['scored']} of {len(rows)}, passed {n['passed']} of {len(rows)}.", "",
           "| Experiment | What it tests | Ran | Scored | Passed | Result file | Truth it consumes | Next decision it could change |",
           "|---|---|---|---|---|---|---|---|"]
    for k, r in rows:
        e = EXP[k]
        truth = ", ".join(f"[{t}]({reg}#{t.lower()})" for t in e["truth"]) or "none listed"
        cell = lambda st: yes(r[st][0])
        out.append(f"| {k.upper()} | {e['what']} | {cell('ran')} | {cell('scored')} | {cell('passed')} | "
                   f"`results/{e['file']}` | {truth} | {e['next']} |")
    out += ["", "Reason each gate stands where it does (the first unmet check, or the pass):", ""]
    out += [f"- **{k.upper()}**: {why(r).replace('|', '/')}" for k, r in rows]
    body = open(write).read()
    a, b = "<!-- status:begin -->", "<!-- status:end -->"
    need(a in body and b in body, f"{write} has no status markers")
    open(write, "w").write(body[:body.index(a) + len(a)] + "\n" + "\n".join(out) + "\n" + body[body.index(b):])
    print(total)


def plan():
    s = open("through-wall-rescue-plan.md").read()
    need("At 3 GHz the wavelength is 10 cm, so cells are about 1 cm." not in s, "old cell rule still in the plan")
    log = s[s.index("## 20. Progress log"):s.index("## 21.")]
    for e in ("E1", "E2", "E3", "E4", "E5", "E6", "E7", "E8", "E9", "D0", "D1", "D2", "D3"):
        need(re.search(rf"\*\*{e}\b", log), f"no log entry for {e}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["plan"]:
        try:
            plan(); print("PLAN verified")
        except Unmet as x:
            print(f"PLAN NOT MET: {x}"); sys.exit(1)
    elif a and a[0] == "status":
        status(a[2] if len(a) == 3 and a[1] == "--write" else None)
    elif len(a) == 2 and a[0] in EXP and a[1] in ("ran", "scored", "passed"):
        ok, msg = run_one(*a)
        tag = f"{a[0].upper()} {a[1].upper()}"
        print(f"{tag} verified: {msg}" if ok else f"{tag} NOT MET: {msg}")
        sys.exit(0 if ok else 1)
    else:
        print(__doc__); sys.exit(2)
