"""Checks for GATES_tonight.md: each reads one result file and prints '<ID> verified' only when the requirement holds.
Requirements are fixed here before the runs; do not edit them to make a gate pass."""
import json, os, sys

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "oneside")
PEOPLE = os.environ.get("PEOPLE_JSON", "m4_hybcal_v4.json")   # official people result, point bodies calibrated to Schultz (2026-12-14; was the mesh-body m4_pp_diffr_dropmiss.json)


def people():
    d = json.load(open(os.path.join(R, PEOPLE)))
    return d["by_jitter"][next(iter(d["by_jitter"]))]


def spray(v, tag):
    return json.load(open(os.path.join(R, f"spray_{v}{tag}_cf0.3_rep.json")))["heights"]


def check(gate):
    if gate == "selftest":   # the checks must fail on a result that misses: the old people run had 242 blobs per scan
        old = json.load(open(os.path.join(R, "m4_pp_diffr.json")))["by_jitter"]
        r = old[next(iter(old))]
        return r["extra_blobs_per_scan"] >= 1, "selftest"
    if gate == "T1":   # false alarms: under 1 extra blob per scan on real frames, at most 5% of empty scans alarm
        r = people(); return r["extra_blobs_per_scan"] < 1 and r["false_alarm_empty"] <= 0.05, gate
    if gate == "T2":   # upstairs standing person: found and on the right floor in at least 10 of 12 scans
        p = people()["per_target"]["P4_standing_up"]; return p["hit"] >= 10 / 12 and p["floor_right"] >= 10 / 12, gate
    if gate == "T3":   # human against cat: every person and the cat classed right in at least 80% of the scans where found
        t = people()["per_target"]; return all(v["class_right"] >= 0.8 for v in t.values()), gate
    if gate == "T4":   # walking person found in at least 10 of 12 scans
        return people()["per_target"]["P2_walking_living"]["hit"] >= 10 / 12, gate
    if gate == "T5":   # lying person on the right floor in at least 10 of 12 scans
        p = people()["per_target"]["P3_lying_maid_bed"]; return p["hit"] * p["floor_right"] >= 10 / 12, gate   # floor_right is over found scans (fixed 2026-12-14)
    if gate == "T6":   # knee rows: ghosts under 0.30 at every knee height on A and held-out B, with at least 7 objects dotted
        tag = os.environ.get("KNEE_TAG", "_knee_vc2")
        ok = True
        for v in ("A", "B"):
            for h in spray(v, tag).values():
                ok &= h["ghost"] < 0.30 and len(h["objects_with_dots"]) >= 7
        return ok, gate
    if gate == "T8":   # point bodies: median estimated RCS of every found target within 4 dB of its modelled broadside RCS (fixed 2026-12-14 before the run)
        import numpy as np
        sys.path[:0] = [os.path.join(R, "..", "..", "sim", "lab"), os.path.join(R, "..", "..", "sim")]
        import point_bodies as PB
        truth = {}
        for n, c, ax in PB.parts("A"):
            truth[n] = truth.get(n, 0) + PB.ellipsoid_rcs(ax, np.array([[0, -1.0, 0]]))[0][0] * abs(PB.GAMMA) ** 2
        cal = float(os.environ.get("CAL_DB", "-4.3" if "hybcal" in PEOPLE else "0"))   # calibrated frames scale every body by -4.3 dB
        pt = people()["per_target"]; ok = True
        for n, v in pt.items():
            if v["rcs_db"]:
                err = float(np.median(v["rcs_db"])) - (10 * np.log10(truth[n]) + cal)
                print(f"  {n}: median {np.median(v['rcs_db']):.1f} dBsm, modelled {10*np.log10(truth[n]) + cal:.1f}, error {err:+.1f} dB")
                ok &= abs(err) <= 4.0
            else:
                print(f"  {n}: not found"); ok = False
        return ok, gate
    if gate == "T7":   # the hardware spec has no line still marked pending
        s = open(os.path.join(R, "..", "..", "docs", "research", "audit", "HARDWARE_SPEC.md")).read().lower()
        return "pending" not in s, gate
    raise SystemExit(f"unknown gate {gate}")


if __name__ == "__main__":
    ok, g = check(sys.argv[1])
    print(f"{g} verified" if ok else f"{g} NOT met")
    sys.exit(0 if ok else 1)
