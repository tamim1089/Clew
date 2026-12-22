"""Mole: shared card code for the DOORS and FEATURES sheets. Simulated, 20 m outside the garden wall.
Same trace as claude_far_card.py (neon_hood_test.py read and patched in memory) with: a change to the house made just before the scene is built,
one antenna row per file, senders every 0.8 m with receivers within 0.85 m (half the senders, same midpoints). AIM, EVEN, UNION come from the environment."""
import os, sys, shutil, time, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [os.path.dirname(HERE), HERE]
OUT = os.environ.get("CARD_OUT", "/content/neon_out"); VILLA, SIDE, OFF = "G502", "east", 20.0
SHA_RULE = "5020f004f1c14179"


def box(name, mat, b, cls="unit"):
    return dict(name=name, mat=mat, cls=cls, box=tuple(round(float(v), 3) for v in b))


def trace(tag, rows, change):
    """one file, raw_hollow_G502_east_far20_<tag>.npz; skipped when it is already there"""
    p = f"{OUT}/raw_hollow_{VILLA}_{SIDE}_far20_{tag}.npz"
    if os.path.exists(p): print("kept", p, flush=True); return p
    os.environ.update(VILLA=VILLA, HARD="1", SIDE=SIDE); import villa as V
    dist = round(OFF + V.GAPS[SIDE], 3)
    s = open(os.path.join(HERE, "neon_hood_test.py")).read()
    def put(a, b):
        nonlocal s; assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
    put('    else:\n        case_name = "A_bnd"\n', '    elif mode == "far":\n        V.BEHIND[:] = [w for w in V.BEHIND if w["name"].startswith("plot_")]; V.FURNITURE[:] = [f for f in V.FURNITURE if f["cls"] != "car"]; CHANGE(V); K.TX_DX, K.PANEL_W = 0.8, 0.85; case_name = "A_bnd"\n    else:\n        case_name = "A_bnd"\n')
    put("    from scan_small import profile, EDGES\n", "    EDGES = np.zeros(2); profile = lambda *a: [np.zeros(1)] * 4\n")
    s = s.split('if __name__ == "__main__":')[0]; g = dict(__name__="far", __file__=os.path.join(HERE, "neon_hood_test.py"), CHANGE=change); exec(compile(s, "neon_hood_test_far", "exec"), g)
    g["trace_hood_side"](VILLA, SIDE, dist, 40.0, rays=int(os.environ.get("NEON_RAYS", "8000000")), rows_list=(rows,), tag_extra=tag, mode="far")
    return p


def as_west(p, name):
    """The east scan handed to the frozen code as a west face: same side frame (house y along, height, distance), so depth becomes metres in from the east face."""
    os.makedirs(f"{OUT}/as_west", exist_ok=True)
    os.makedirs("/tmp/claude-1000/s/314614984985/scratchpad", exist_ok=True)          # crane_far_score.py writes its delayed copy to this fixed path
    q = f"{OUT}/as_west/raw_hollow_{VILLA}_west_far20_{name}.npz"; shutil.copy(p, q)
    return q


def jobs(todo, minutes):
    """run the traces in order; stop before one that would pass the card limit"""
    t0 = time.time(); last = 0.0; done = {}
    for tag, rows, change in todo:
        used = time.time() - t0
        if used + last * 1.05 > minutes * 60: print(f"card limit {minutes} min: {tag} NOT traced ({used / 60:.1f} min used)", flush=True); continue
        t = time.time(); done[tag] = trace(tag, rows, change); last = max(time.time() - t, 0.0) or last
        print(f"{tag}: {(time.time() - t) / 60:.1f} min, {(time.time() - t0) / 60:.1f} min in all", flush=True)
    return done


def check(todo, folder):
    """laptop: build each changed scene, trace nothing"""
    os.environ.update(VILLA=VILLA, HARD="1", SIDE=SIDE, ELEMENT="tr38901", HOLLOW="1")
    import importlib, villa as V, walk_hollow as K
    for tag, rows, change in todo:
        importlib.reload(V); V.BEHIND[:] = [w for w in V.BEHIND if w["name"].startswith("plot_")]; change(V)
        K.DATA = folder; os.environ["VILLA"] = f"{VILLA}_check_{tag}"; xml, objs = K.build("A_bnd"); os.environ["VILLA"] = VILLA
        print(tag, rows, "scene built:", len(objs), "objects;", sum(f["name"].startswith(("door_", "feat_")) for f in V.FURNITURE), "door leaves and features", flush=True)
