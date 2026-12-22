"""Export valid repaired-simulator non-contact standoff reconstructions into app/villas/<VILLA>.json.

Populates:
  - valid_repaired: true, method: "Non-contact standoff 4x4 CP 4MHz (zero wall contact, HOLLOW=1)"
  - Both Ground Floor and Upper Floor (where scanned)
  - 3 confidence tiers: found (sure), likely (dashed/translucent), filled (empty - we never hallucinate walls!),
    unseen (hatched unknown zones where both sides were masked by optical cavity lines)
  - Doors (open/shut/uncertain), furniture boxes (likely, never inventing furniture names!), honest people note
  - Exact ground truth (walls, doors, furniture, stairs, people, cat) for Real / Both view toggle!
"""
import os, sys, json, importlib
os.environ["HARD"] = "1"
sys.path[:0] = ["sim", "sim/lab"]

import numpy as np

def wall_pieces_for_floor(V, w, floor_idx):
    z_base = 0.0 if floor_idx == 0 else 3.5
    z_top = 3.5 if floor_idx == 0 else 7.0
    if w["z"][1] <= z_base + 0.05 or w["z"][0] >= z_top - 0.05:
        return []
    pcs = []
    # Use villa.wall_pieces if available, clamped to floor z
    for s0, s1, z0, z1 in V.wall_pieces(w):
        zz0 = max(z0, z_base) - z_base
        zz1 = min(z1, z_top) - z_base
        if zz1 > zz0 + 0.05:
            pcs.append([round(float(s0), 2), round(float(s1), 2), round(float(zz0), 2), round(float(zz1), 2)])
    return pcs

def build_floor_json(V, floor_idx, rec_walls, rec_sure, rec_likely, rec_unseen, rec_df=None):
    z_base = 0.0 if floor_idx == 0 else 3.5
    z_top = 3.5 if floor_idx == 0 else 7.0
    Dp = float(V.OUT["depth"])

    shell = []
    truth_walls = []
    for w in V.WALLS:
        pcs = wall_pieces_for_floor(V, w, floor_idx)
        if not pcs: continue
        is_outer = (w.get("grp") == "out")
        entry = dict(axis=w["axis"], at=round(float(w["at"]), 3), pieces=pcs, outer=is_outer)
        truth_walls.append(entry)
        if is_outer:
            shell.append(dict(axis=w["axis"], at=round(float(w["at"]), 3), pieces=pcs))

    truth_things = []
    for f in V.FURNITURE:
        bx = f["box"]
        if bx[0] < -0.1 or bx[1] > 15.1 or bx[2] < -0.1 or bx[3] > Dp + 0.1: continue
        if bx[5] <= z_base + 0.05 or bx[4] >= z_top - 0.05: continue
        if f["name"].startswith("gate_"): continue
        cls = "door" if f["name"].startswith("door_") else "thing"
        truth_things.append(dict(
            box=[round(float(bx[0]), 2), round(float(bx[1]), 2), round(float(bx[2]), 2), round(float(bx[3]), 2),
                 round(max(0.0, float(bx[4]) - z_base), 2), round(min(3.5, float(bx[5]) - z_base), 2)],
            cls=cls, name=f["name"]
        ))

    truth = dict(walls=truth_walls, things=truth_things)
    if floor_idx == 0:
        st = V.STAIRS
        truth["stairs"] = [round(float(st["x"][0]), 2), round(float(st["x"][1]), 2),
                           round(float(st["y0"]), 2), round(float(st["y0"] + st["n"] * st["run"]), 2)]
    # Truth people and cat on this floor
    ppl_t = []
    cat_t = None
    for p in V.PEOPLE:
        bx = p["box"]
        if bx[5] <= z_base + 0.05 or bx[4] >= z_top - 0.05: continue
        cx, cy = round(0.5*(bx[0]+bx[1]), 2), round(0.5*(bx[2]+bx[3]), 2)
        if p.get("cls") == "human":
            ppl_t.append([cx, cy])
        elif p.get("cls") == "animal":
            cat_t = [cx, cy]
    if ppl_t: truth["people"] = ppl_t
    if cat_t: truth["cat"] = cat_t
    elif ppl_t: truth["cat"] = [-10.0, -10.0]  # villa.html expects truth.cat when truth.people exists!

    fs = rec_walls["frozen_sure"]
    # wall_score format in villa.html: [shown_m, total_m, drawn_m, wrong_m]
    wall_score = [round(fs["shown_m"], 1), round(rec_walls["tot_wall_m"], 1),
                  round(fs["drawn_m"], 1), round(fs["wrong_m"], 1)]

    # Doors and furniture boxes from dual-height extraction (only if scanned!)
    doors_out = []
    boxes_out = []
    door_score = None
    thing_score = None
    if rec_df:
        for ax, at, a, b, kind, _ in rec_df.get("doors_det", []):
            doors_out.append([ax, at, a, b, kind])
        ds = rec_df.get("doors_det_score", {})
        if ds:
            door_score = dict(open=ds["open_tot"], open_found=ds["open_found"],
                              shut=ds["shut_tot"], shut_found=ds["shut_found"],
                              marks=ds["marks"], right=ds["right_marks"])
        boxes_out = rec_df.get("boxes", [])
        thing_score = rec_df.get("thing_score")

    floor_obj = dict(
        found=rec_sure,
        likely=rec_likely,
        filled=dict(x=[], y=[]),
        shell=shell,
        truth=truth,
        wall_score=wall_score,
        unseen=rec_unseen if rec_unseen else [],
        doors=doors_out,
        boxes=boxes_out,
    )
    if door_score: floor_obj["door_score"] = door_score
    if thing_score: floor_obj["thing_score"] = thing_score
    return floor_obj

def export_all(results_json, app_villas_dir):
    res = json.load(open(results_json))
    exported = []
    for v, vrec in res["villas"].items():
        os.environ["VILLA"] = v; os.environ["SIDE"] = "west"
        import villa as V; importlib.reload(V)
        floors = []
        floors.append(build_floor_json(
            V, 0, vrec["gf_walls"], vrec["gf_sure"], vrec["gf_likely"],
            vrec.get("gf_unseen", []), vrec.get("gf_doors_furn")
        ))
        if "uf_walls" in vrec:
            floors.append(build_floor_json(
                V, 1, vrec["uf_walls"], vrec["uf_sure"], vrec["uf_likely"],
                vrec.get("uf_unseen", []), vrec.get("uf_doors_furn")
            ))
        out = dict(
            status="simulated",
            valid_repaired=True,
            villa=v,
            set="dev" if v == "G502" else "unseen frozen test",
            method="non-contact standoff 4x4 CP 4MHz dual-height (hollow blocks)",
            width=15.0,
            depth=round(float(V.OUT["depth"]), 3),
            floors=floors,
            rules=dict(
                walls=dict(rule="S2_narrow_cp_dualz (frozen on G502)", tested=(v != "G502"),
                           sha256=res["sha256"][:12]),
            ),
        )
        out_path = os.path.join(app_villas_dir, f"{v}.json")
        with open(out_path, "w") as f:
            json.dump(out, f)
        exported.append(v)
        print(f"Exported {out_path} ({len(floors)} floors)", flush=True)

    # Update list.json: put newly exported valid repaired villas FIRST, keep legacy demos after
    list_path = os.path.join(app_villas_dir, "list.json")
    old = json.load(open(list_path)) if os.path.exists(list_path) else []
    new_list = exported + [x for x in old if x not in exported]
    with open(list_path, "w") as f:
        json.dump(new_list, f)
    print(f"Updated {list_path}: first items = {new_list[:6]}", flush=True)

if __name__ == "__main__":
    export_all(sys.argv[1], sys.argv[2])
