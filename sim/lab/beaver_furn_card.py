"""Beaver: furniture from 20 m, on the card (test group 2 FURNITURE, 78 rows). SIMULATED. Queue only after the scan check has passed.

  AIM=0.9 EVEN=0.8,0.5 UNION=2 NEON_RAYS=1000000 python3 -u sim/lab/beaver_furn_card.py      (alone on the card)
  -> /content/neon_out/beaver_furn.txt and .json (small, bring home); raw scans in /content/neon_out/beaver_furn/ (stay on the card)
  CARD_DRY=1 (laptop): no trace. Point reflectors stand in for the tracer, to check the spots, the scenes and the reading.

Scene: G502 as the 20 m scans have it (garden walls and gates stay, neighbours and cars go). Looks: A = as it is; B = A plus 36 pieces at the spots
below; A2 = A again with other random numbers on every 4th window (the luck floor; a same-seed difference has less luck in it than that). The looks of one window are traced one after another in one process with the same seed.
Passes, each one walk of one row so that it can be read alone: front 2.3 m, west 2.3 m, front 2.8 m, west 2.8 m. Every 4th window is traced first,
then the other even ones, then the odd ones, so a pass cut off by time still covers the whole walk; under a quarter it is not read. No window starts if it and the reading would pass BUDGET_MIN (19).
Before every trace the card must have CARD_ROOM_MIB (10240) of room, or the job stops itself (one far scan fills 6 to 10 GB of 15). Rays: 1e6 aimed is about 3 times more rays on the house per turn than the 8e6 evenly spread of the far scans (estimate).

Per piece and pass, levels in dB against the house face's own echo (1 uW noise, as Fox's rule):
  level   strongest spot of the difference of the two complex pictures (B - A) at the piece
  peak    strongest spot of B at the piece;  clutter = 90th percentile of A in a ring 0.4 to 1.5 m round it
  floor   the same difference between A2 (other seed) and A on the twin windows (fewer antennas and all-new luck, so it reads high)
  boxed   Fox's box rule (fox_far_w.py, his code; the picture's extent set per side, the reference window moved onto the face echo) puts a box within 0.4 m of the near face in B
  bare    the same box test on A (a yes means the box is not the piece)
  line    metres of rule-C wall line (crane_far_c.py) at the piece that B has and A has not
PASS LINE (the group's tick): a piece passes a pass when peak - clutter >= 0, boxed and not bare, and level - floor >= 6.
UNDER THE CLUTTER (the group's rule-out, here on pole rows only; no drone row is traced): peak - clutter < 0 on every pass read.

KILL LINE: the same test is run on empty spots of the same sizes, 0.5 m or more from every added piece (10 per size where they fit). With p = (empty
spots passing + 1) / (empty spots + 2), the job is KILLED if 36 spots at that rate would give as many passes as the pieces more than 1 time in 20.
(About 300 empty spots fit. If none passes, one passing piece is still called luck, 1 time in 9, and two are not.)

PREDICTION, written 2026-12-23 03:59 before any run. It replaces the one of 00:10, which was made before the simulator weakened small faces
(sim/small_faces.py, 03:52, Hawk: pieces 0 to 32 dB weaker, a desk 54):
  pieces passing on any pass: 0 to 3 of 36, fridge or electric cabinet first;   under the clutter on every pass read: 28 or more of 36;
  level - floor >= 6 dB: 4 to 16 of 36;   empty spots passing: under 2 in 100;   the job is KILLED (luck does as well): chance 6 in 10.
  00:10, kept for the record: 0 to 4 pass, 25 or more under the clutter, 8 to 24 over the floor, under 2 m of new rule-C line.

CHECKED ON THE LAPTOP (stored G502 front far scan, row 2.3 m; planted point echoes at four pieces, dB against the house face):
  -30 dB: the 4 planted pieces pass, no other piece, 0 of 303 empty spots.   -40 dB: 3 of 4 pass, 0 empty (the floor comes from a quarter of the
  walk, about 6 dB above the full walk's, so the level test is on the strict side).   +3 dB: everything smears, 82 empty spots pass, KILLED.
"""
import os, sys, time, json, math, runpy, subprocess, traceback
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.dirname(HERE), HERE]; os.chdir(ROOT)
VILLA, OFF, WIN = "G502", 20.0, 0.4
DRY = os.environ.get("CARD_DRY") == "1"
RAYS = int(float(os.environ.get("NEON_RAYS", "1000000")))
BUDGET = float(os.environ.get("BUDGET_MIN", "19")) * 60
PASSES = [(p.split(":")[0], float(p.split(":")[1])) for p in os.environ.get("CARD_PASSES", "front:2.3,west:2.3,front:2.8,west:2.8").split(",")]   # not PASSES: walk_hollow.py has one
OUT = os.environ.get("CARD_OUT", "/content/neon_out")
CRANE_DIR = "/tmp/claude-1000/s/314614984985/scratchpad"                 # crane_far_score.one writes its delayed copy of a file there
MATS = {"leaf": (5.0, 0.1, 0.05), "water": (75.0, 2.0, 0.3)}            # assumed values, not in the villa's own table
ROOM = int(os.environ.get("CARD_ROOM_MIB", "10240"))                    # MiB of card memory that must be free (or ours) before each trace
T0 = time.time()


# ---------------------------------------------------------------- the pieces: name -> rows, footprint (x0, x1, y0, y1), parts
def part(x0, x1, y0, y1, z0, z1, mat):
    return (round(float(x0), 3), round(float(x1), 3), round(float(y0), 3), round(float(y1), 3), z0, z1), mat


def legs(x0, x1, y0, y1, h, mat, s=0.05):
    return [part(a, a + s, b, b + s, 0.0, h, mat) for a in (x0, x1 - s) for b in (y0, y1 - s)]


def pieces():
    P = {}

    def put(name, rows, x0, x1, y0, y1, parts):
        P[name] = dict(rows=rows, box=(x0, x1, y0, y1), parts=parts(x0, x1, y0, y1))
    put("sofa", "P5.7.1 P4.3.19", .92, 2.92, 6.52, 7.42, lambda a, b, c, d: [part(a, b, c, d, 0, .45, "sofa"), part(a, b, d - .25, d, .45, .8, "sofa")])
    put("armchair", "P5.7.2", 11.92, 12.77, 5.12, 5.97, lambda a, b, c, d: [part(a, b, c, d, 0, .45, "sofa"), part(a, b, d - .2, d, .45, .85, "sofa")])
    put("floor_seat", "P5.7.3", 10.82, 12.82, 2.52, 3.22, lambda a, b, c, d: [part(a, b, c, d, 0, .35, "sofa")])
    put("dining_table", "P5.7.5 P4.3.18", 4.32, 5.92, .32, 1.22, lambda a, b, c, d: [part(a, b, c, d, .72, .76, "itu_wood")] + legs(a, b, c, d, .72, "itu_wood"))
    put("dining_chair", "P5.7.6", 2.02, 2.47, 4.82, 5.27, lambda a, b, c, d: [part(a, b, c, d, .42, .47, "itu_wood"), part(a, b, d - .05, d, .47, .9, "itu_wood")] + legs(a, b, c, d, .42, "itu_wood", .04))
    put("bed_double", "P5.7.7", 3.92, 5.52, 7.12, 9.12, lambda a, b, c, d: [part(a, b, c, d, 0, .25, "itu_chipboard"), part(a, b, c, d, .25, .55, "mattress")])
    put("bed_single", "P5.7.7", 9.42, 10.32, 9.22, 11.12, lambda a, b, c, d: [part(a, b, c, d, .25, .5, "mattress")] + legs(a, b, c, d, .25, "itu_wood", .08))
    put("bunk_bed", "P5.7.8", 8.82, 9.72, 2.02, 3.92, lambda a, b, c, d: [part(a, b, c, d, .35, .55, "mattress"), part(a, b, c, d, 1.45, 1.65, "mattress")] + legs(a, b, c, d, 1.8, "itu_metal"))
    put("cot", "P5.7.9", 6.22, 6.92, 5.82, 7.12, lambda a, b, c, d: [part(a, b, c, d, .4, .5, "mattress"), part(a, b, c, c + .02, .5, .9, "itu_wood"), part(a, b, d - .02, d, .5, .9, "itu_wood"),
                                                                   part(a, a + .02, c, d, .5, .9, "itu_wood"), part(b - .02, b, c, d, .5, .9, "itu_wood")] + legs(a, b, c, d, .4, "itu_wood"))
    put("bedside_table", "P5.7.10", 2.12, 2.57, .32, .72, lambda a, b, c, d: [part(a, b, c, d, 0, .55, "itu_chipboard")])
    put("wardrobe", "P5.7.11 P5.4.7 P5.10.19", 6.82, 8.62, 7.72, 8.32, lambda a, b, c, d: [part(a, b, c, d, 0, 2.2, "itu_chipboard")])
    put("chest_of_drawers", "P5.7.12", 6.32, 7.32, 9.92, 10.37, lambda a, b, c, d: [part(a, b, c, d, 0, .9, "itu_chipboard")])
    put("desk", "P5.7.13", 11.62, 13.02, 8.32, 9.02, lambda a, b, c, d: [part(a, b, c, d, .73, .76, "itu_wood"), part(a, a + .03, c, d, 0, .73, "itu_wood"), part(b - .03, b, c, d, 0, .73, "itu_wood")])
    put("office_chair", "P5.7.14", 14.12, 14.67, 5.22, 5.77, lambda a, b, c, d: [part(a, b, c, d, .45, .55, "sofa"), part(a, b, d - .08, d, .55, 1.05, "sofa"), part(a + .25, a + .3, c + .25, c + .3, .05, .45, "itu_metal")])
    put("bookcase", "P5.7.15", 13.72, 14.72, 3.62, 3.92, lambda a, b, c, d: [part(a, a + .03, c, d, 0, 1.8, "itu_wood"), part(b - .03, b, c, d, 0, 1.8, "itu_wood")] + [part(a, b, c, d, z, z + .03, "itu_wood") for z in (.05, .5, .95, 1.4, 1.77)])
    put("tv_and_stand", "P5.7.16", 11.22, 12.62, .42, .82, lambda a, b, c, d: [part(a, b, c, d, 0, .45, "itu_wood"), part(a + .1, b - .1, c + .17, c + .22, .6, 1.3, "itu_metal")])
    put("fridge", "P5.7.17", 3.1, 3.8, 4.4, 5.1, lambda a, b, c, d: [part(a, b, c, d, 0, 1.8, "itu_metal")])
    put("cooker", "P5.7.18", 13.72, 14.32, 6.82, 7.42, lambda a, b, c, d: [part(a, b, c, d, 0, .9, "itu_metal")])
    put("washing_machine", "P5.7.19", 5.92, 6.52, 3.92, 4.52, lambda a, b, c, d: [part(a, b, c, d, 0, .85, "itu_metal")])
    put("kitchen_cabinets", "P5.7.20 P4.3.20", 8.92, 10.72, 4.92, 5.52, lambda a, b, c, d: [part(a, b, c, d, 0, .9, "itu_chipboard")])
    put("kitchen_island", "P5.7.21 P5.9.6 P5.10.20", 2.62, 4.12, 2.82, 3.72, lambda a, b, c, d: [part(a, b, c, d, 0, .86, "itu_chipboard"), part(a, b, c, d, .86, .9, "itu_marble")])
    put("sink", "P5.7.22 P8.6.13", .32, .92, 2.22, 2.72, lambda a, b, c, d: [part(a, b, c, d, 0, .75, "itu_chipboard"), part(a, b, c, d, .75, .85, "itu_metal")])
    put("bathtub", "P5.7.23", 8.82, 10.52, .32, 1.07, lambda a, b, c, d: [part(a, b, c, d, 0, .08, "itu_marble"), part(a, b, c, c + .04, .08, .55, "itu_marble"), part(a, b, d - .04, d, .08, .55, "itu_marble"),
                                                                        part(a, a + .04, c, d, .08, .55, "itu_marble"), part(b - .04, b, c, d, .08, .55, "itu_marble")])
    put("shower_screen", "P5.7.24", 6.92, 7.82, .32, .37, lambda a, b, c, d: [part(a, b, c, c + .01, 0, 2.0, "itu_glass")])
    put("toilet", "P5.7.25", .32, .72, 8.22, 8.87, lambda a, b, c, d: [part(a, b, c + .15, d, 0, .4, "itu_marble"), part(a, b, c, c + .15, 0, .75, "itu_marble")])
    put("water_heater", "P5.7.26", 4.42, 4.87, 10.72, 11.17, lambda a, b, c, d: [part(a, b, c, d, .3, 1.5, "itu_metal")])
    put("mirror", "P5.7.27", 3.52, 4.52, 5.82, 5.87, lambda a, b, c, d: [part(a, b, c, c + .02, .3, 1.9, "itu_metal")])
    put("lamp", "P5.7.29", 8.22, 8.57, 9.32, 9.67, lambda a, b, c, d: [part(a + .155, a + .195, c + .155, c + .195, 0, 1.5, "itu_metal"), part(a, b, c, d, 1.5, 1.75, "sofa")])
    put("plant", "P5.7.30", 2.82, 3.32, 8.12, 8.62, lambda a, b, c, d: [part(a + .08, b - .08, c + .08, d - .08, 0, .35, "itu_marble"), part(a, b, c, d, .35, 1.2, "leaf")])
    put("glass_table", "P5.9.5", 9.62, 10.62, 6.82, 7.42, lambda a, b, c, d: [part(a, b, c, d, .42, .45, "itu_glass")] + legs(a, b, c, d, .42, "itu_metal", .04))
    put("rug", "P4.6.19", 4.72, 6.72, 1.82, 3.32, lambda a, b, c, d: [part(a, b, c, d, .005, .02, "sofa")])
    put("electric_cabinet", "P4.6.13", 13.72, 14.52, .32, .62, lambda a, b, c, d: [part(a, b, c, d, 0, 1.8, "itu_metal")])
    put("under_stairs_store", "P4.6.12", 7.38, 8.18, 2.86, 3.66, lambda a, b, c, d: [part(a, b, c, d, 0, 1.0, "itu_chipboard")])
    put("two_chairs", "P5.10.15 P5.10.16", 1.82, 2.97, 9.52, 9.97, lambda a, b, c, d: [q for x in (a, b - .45) for q in [part(x, x + .45, c, d, .42, .47, "itu_wood"), part(x, x + .45, d - .05, d, .47, .9, "itu_wood")] + legs(x, x + .45, c, d, .42, "itu_wood", .04)])
    put("cabinet_near_wall", "P5.9.13", 12.02, 12.82, 10.82, 11.22, lambda a, b, c, d: [part(a, b, c, d, 0, .9, "itu_chipboard")])
    put("cabinet_in_corner", "P5.9.16 P1.8.10", 14.22, 14.82, 9.72, 10.32, lambda a, b, c, d: [part(a, b, c, d, 0, 1.2, "itu_chipboard")])
    return P


def empty_spots(P, depth, each=10):
    """Chance control: for every piece, up to `each` footprints of its size where nothing is added (0.5 m or more from every added piece), the same on every run"""
    rng, out = np.random.default_rng(1), []
    for name, p in P.items():
        w, h = p["box"][1] - p["box"][0], p["box"][3] - p["box"][2]
        free = [(x, y) for x in np.arange(0.2, 15 - 0.2 - w, 0.35) for y in np.arange(0.2, depth - 0.2 - h, 0.35)
                if all(max(q["box"][0] - (x + w), x - q["box"][1], q["box"][2] - (y + h), y - q["box"][3]) >= 0.5 for q in P.values())]
        for i in rng.permutation(len(free))[:each]:
            x, y = free[i]
            out.append((name, (round(float(x), 2), round(float(x + w), 2), round(float(y), 2), round(float(y + h), 2))))
    return out


def luck(k, n, p):
    """chance that k or more of n would pass if each passed with probability p"""
    return float(sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1)))


def furniture_look(P):
    return [dict(name=f"bv_{n}_{i}", cls="beaver", mat=m, box=b) for n, p in P.items() for i, (b, m) in enumerate(p["parts"])]


# ---------------------------------------------------------------- the trace (one pass = one side, one row)
def far_module(run):
    """claude_far_card's patched copy of the far scan script, cut at its window loop: everything before it (scene, far mode, antennas) is the far scans' own."""
    argv, was = sys.argv, os.environ.get("DRY")
    sys.argv = ["claude_far_card.py", VILLA, "west", "20", "x"]; os.environ["DRY"] = "1"
    try:
        C = runpy.run_path(os.path.join(HERE, "claude_far_card.py"))
    finally:
        sys.argv = argv
        os.environ.pop("DRY") if was is None else os.environ.__setitem__("DRY", was)
    s = C["s"]
    mark = "    H_list, HH_list, T_list, R_list = [], [], [], []\n"
    assert s.count(mark) == 1, "the far scan script has changed"
    s = s[:s.index(mark)] + "    return RUN(V=V, K=K, A=A, side=side, xml=xml, objs=objs, end=end, case=case_name, dist=float(dist_m))\n"
    a = "import walk_hollow as K; importlib.reload(K)"
    assert s.count(a) == 1
    # walk_hollow is read afresh on the first pass only (it takes the env settings then). A second reload would drop the edge-tone wrapper round run_window while
    # hollow_rims still says it is on, so later passes would trace with stale edge geometry.
    s = s.replace(a, "import walk_hollow as K; K = K if getattr(K, '_card', False) else importlib.reload(K); K._card = True; K.DATA = os.environ.get('CARD_SCENES', K.DATA)")
    g = dict(__name__="far", __file__=os.path.join(HERE, "neon_hood_test.py"), RUN=run)
    exec(compile(s, "far_scan_cut", "exec"), g)
    return g, C["V"]


def windows(K, dist, end, h):
    """the far scan's own walk: (window start, senders, receivers) in the side's frame"""
    tx = [(x, -dist, h) for x in np.arange(-0.5, end - 1.0, K.TX_DX)]
    rx = [(x, -dist, h) for x in np.arange(-0.5 + K.RX_DX / 2, end - 1.0, K.RX_DX)]
    for a_x in np.arange(-0.5, end - 1.0, WIN):
        t = [p for p in tx if a_x - 1e-9 <= p[0] < a_x + WIN - 1e-9]
        r = [p for p in rx if any(abs(p[0] - q[0]) <= K.PANEL_W + 1e-9 for q in t)]
        if t:
            yield round(float(a_x), 2), t, r


def path_len(t, r, pts, dist):
    """path of each pair to each point (u, d, z), with the block and garden wall's extra path, as Fox's focusing has it (DRY only)"""
    T_OUT, EPS = 0.20, 3.15
    u, d, z = (np.asarray([p[i] for p in pts], float)[None, :] for i in range(3))
    Y = dist + d; L = 0.0
    for ant in (t, r):
        leg = np.sqrt((ant[:, :1] - u) ** 2 + Y ** 2 + (ant[:, 2:3] - z) ** 2); c = Y / leg
        cross = ant[:, 2:3] - (ant[:, 2:3] - z) * 20.0 / Y
        L = L + leg + T_OUT * (np.sqrt(EPS - 1 + c * c) - c) * (1 + (cross < 2.0))
    return L


def fake_window(job, look, side, t, r, F, dist, rng):
    """DRY: face mirror echo, a few fixed clutter points, and in B the job's test reflectors; A2 = A with a little luck added"""
    t, r = np.asarray(t, float), np.asarray(r, float)
    T = np.repeat(t[None], len(r), 0).reshape(-1, 3); R = np.repeat(r[:, None], len(t), 1).reshape(-1, 3)
    k = -2j * np.pi * F / 299792458.0
    face = np.sqrt((T[:, 0] - R[:, 0]) ** 2 + (T[:, 2] - R[:, 2]) ** 2 + (2 * dist) ** 2) + 0.31      # + the block, so that it focuses at depth 0
    amp = 1.1e-4 * 20 / 22
    H = amp * np.exp(k[None] * face[:, None])
    pts = [(u, d, 0.0, -60) for u in (2.0, 6.5, 9.0) for d in (3.0, 7.5)]
    if look not in ("A", "A2"):
        pts += job.fake_points(look, side)
    L = path_len(T, R, [p[:3] for p in pts], dist)
    for n, p in enumerate(pts):
        H = H + amp * 10 ** (p[3] / 20) * np.exp(k[None] * L[:, n:n + 1])
    if look == "A2":
        H = H + amp * 10 ** (-75 / 20) * (rng.standard_normal(H.shape) + 1j * rng.standard_normal(H.shape))
    return H.reshape(len(r), len(t), len(F)).astype(np.complex64)


def card_memory():
    """(free, this process's own) card memory in MiB, as people_v4_paths.py asks it; None without a card (laptop)."""
    try:
        free = int(subprocess.run(["nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=20).stdout.split()[0])
        r = subprocess.run(["nvidia-smi", "--query-compute-apps=pid,used_memory", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=20).stdout
        return free, sum(int(q.split(",")[1]) for q in r.splitlines() if q.split(",")[0].strip() == str(os.getpid()) and q.split(",")[1].strip().isdigit())
    except (OSError, IndexError, ValueError, subprocess.TimeoutExpired):
        if os.path.exists("/dev/nvidia0") and os.path.isdir("/content"):
            raise SystemExit("cannot read the card's free memory: no trace is started")
        return None


def room_or_stop(st):
    """True if the next trace may start: at least ROOM MiB free or already held by this job. It waits half a minute for a passing shortage, then says stop.
    Colab can hide process ids from nvidia-smi, so what the job holds is also taken from the drop in free memory over its own first trace (st["held"])."""
    for k in range(6):
        m = card_memory()
        if m is None:
            return True
        if st["free0"] is None:
            st["free0"] = m[0]; print(f"card: {m[0]} MiB free before the first trace, {ROOM} asked before each", flush=True)
        room = m[0] + max(m[1], st["held"] or 0)
        if room >= ROOM:
            return True
        time.sleep(6)
    print(f"STOP: only {room} MiB of room on the card, a trace may need {ROOM}. Something else is using the card.", flush=True)
    return False


def one_pass(job, st, V, K, A, side, xml, objs, end, case, dist):
    V.CUSTOM.update(MATS)
    h, rng = st["h"], np.random.default_rng(5)
    if not hasattr(K, "patient_plain"):                                    # the scan waits 10 minutes for memory by default; this job has 20 in all
        K.patient_plain = K.patient
        K.patient = lambda f, *k: K.patient_plain(f, *k, tries=3, pause=10)
    scenes = {"A": (xml, objs)}
    for look, things in job.looks(side).items():
        V.FURNITURE.extend(things); os.environ["VILLA"] = f"{VILLA}_nh_{side}_bv{job.name}{look}"
        scenes[look] = K.build(case)
        os.environ["VILLA"] = VILLA; del V.FURNITURE[len(V.FURNITURE) - len(things):]
    wins = list(windows(K, dist, end, h))
    starts = [a for a, _, _ in wins]
    want = {look: job.wanted(look, side, starts) for look in list(scenes) + ["A2"] if look != "A"}
    calls = lambda n: 1 + sum(wins[n][0] in want[q] for q in want)
    order = [*range(0, len(wins), 4), *range(2, len(wins), 4), *range(1, len(wins), 2)]    # every 4th window first: a quarter of the traces already covers the whole walk
    least = len(range(0, len(wins), 4))
    need = sum(calls(n) for n in order[:least])
    if st["per"] and time.time() - T0 + need * st["per"] + st["read_s"] > BUDGET:
        print(f"pass {side} {h} m: a quarter of it needs about {need * st['per'] / 60:.1f} min and does not fit, left out", flush=True)
        st["left"].append(f"{side} {h}"); return
    store = {look: [] for look in ["A"] + list(want)}
    seed0, t_pass, traced, whole = K.SEED, time.time(), 0, 0
    try:
        for n in order:
            a_x, t, r = wins[n]
            per = (time.time() - t_pass) / traced if traced else st["per"] or 0.0
            if time.time() - T0 + calls(n) * per + st["read_s"] > BUDGET:
                print(f"pass {side} {h} m: out of time after {whole} of {len(wins)} windows", flush=True); break
            for look in ["A"] + [q for q in want if a_x in want[q]]:
                if not DRY and not room_or_stop(st):
                    st["stop"] = True; raise MemoryError("no room on the card")
                if DRY:
                    H = fake_window(job, look, side, t, r, K.FREQS, dist, rng)
                else:
                    th, rh = A.to_house(side, t), A.to_house(side, r)
                    xm, om = scenes["A" if look == "A2" else look]
                    K.SEED = seed0 + 17 if look == "A2" else seed0      # turns use SEED + 1000 * turn, so A2 shares none of them
                    K.run_split(xm, om, [(*p, "p") for p in th], [(*p, "p") for p in rh], 8, RAYS)
                    K.SEED = seed0
                    H = (K.H_HOLLOW * K.ELEMENT_SCALE).astype(np.complex64)
                    if st["held"] is None and st["free0"] is not None:
                        st["held"] = max(st["free0"] - card_memory()[0], 0); print(f"card: the job holds {st['held']} MiB between traces", flush=True)
                traced += 1
                for i, q in enumerate(r):
                    for j, p in enumerate(t):
                        if abs(q[0] - p[0]) <= K.PANEL_W:
                            store[look].append((H[i, j], p, q, n))
            whole += 1
            if whole % 5 == 1:
                print(f"  pass {side} {h} m: {whole}/{len(wins)} windows, {(time.time() - t_pass) / traced:.1f} s a trace, {(time.time() - T0) / 60:.1f} min in", flush=True)
    except Exception:
        traceback.print_exc(); st["stop"] = True
    K.SEED = seed0
    if traced:
        st["per"] = (time.time() - t_pass) / traced
    if whole < least:
        print(f"pass {side} {h} m: only {whole} windows, not yet a quarter walk, not read", flush=True); st["left"].append(f"{side} {h}"); return
    d = f"{OUT}/beaver_{job.name}"; os.makedirs(d, exist_ok=True)
    files = {}
    for look, rows in store.items():
        rows = [x for x in rows if x[3] in order[:whole]]                  # only windows of which every look was traced
        if not rows:
            continue
        H = np.array([x[0] for x in rows], np.complex64); tx = np.array([x[1] for x in rows], np.float32); rx = np.array([x[2] for x in rows], np.float32)
        files[look] = f"{d}/raw_hollow_{VILLA}_{side}_far20_{job.name}{look}r{int(round(h * 10))}.npz"
        np.savez_compressed(files[look], H_hollow=H, tx=tx, rx=rx, freqs=K.FREQS, side=side, dist=dist, rays=RAYS, win=np.array([x[3] for x in rows]),
                            aim=os.environ.get("AIM", ""), even=os.environ.get("EVEN", ""), union=os.environ.get("UNION", ""), status="made-up" if DRY else "simulated")
    W, D = 15.0, float(A.DEPTH)
    t_read = time.time()
    job.read(st, side, h, dist, files, (W, D) if side == "front" else (D, W))
    st["read_s"] = max(30.0, time.time() - t_read)
    print(f"  read in {time.time() - t_read:.0f} s", flush=True)
    st["done"].append(f"{side} {h}" + ("" if whole == len(wins) else f" ({whole} of {len(wins)} windows)"))


def engine(job):
    if not DRY:
        assert os.environ.get("AIM") and os.environ.get("EVEN") and os.environ.get("UNION"), "set AIM=0.9 EVEN=0.8,0.5 UNION=2 (the far scans' settings)"
    os.makedirs(OUT, exist_ok=True); os.makedirs(CRANE_DIR, exist_ok=True)
    st = dict(per=None, h=None, done=[], left=[], stop=False, free0=None, held=None, read_s=90.0)
    g, V = far_module(lambda **kw: one_pass(job, st, **kw))
    job.write(st)                                                          # a result file from the start, whatever happens later
    for side, h in PASSES:
        if st["stop"]:
            st["left"].append(f"{side} {h}"); continue
        st["h"] = h
        g["trace_hood_side"](VILLA, side, round(OFF + float(V.GAPS[side]), 3), 40.0, rays=RAYS, rows_list=((h,),), tag_extra=f"bv{job.name}", mode="far")
        job.write(st)
    job.write(st)
    print(open(f"{OUT}/beaver_{job.name}.txt").read(), flush=True)
    print(f"done: passes {st['done']}, left out {st['left']}, {(time.time() - T0) / 60:.1f} min, result {OUT}/beaver_{job.name}.txt and .json", flush=True)


# ---------------------------------------------------------------- reading
def fox_tools():
    """Fox's far focusing and box rule, run from his wrapped copy (fox_far_w.py: the range profile repeats every 37.5 m and the path from 20 m is longer).
    Set from outside: the file it opens, the picture's extent, and the reference window. From 20 m the face echo peaks at d = -0.16 m (the block's extra path);
    his window of -0.05..0.05 sits 6 to 14 dB under that peak, so it is -0.35..0.05 here and dB really are against the face."""
    src = open("sim/lab/fox_far_w.py").read().split("\ndef hits(")[0]
    for old, new in (('S = T.load(f"results/neon/raw_hollow_{villa}_{side}_{tag}.npz", 1)', 'S = T.load(PATH, SEED_)'),
                     ("u = np.arange(0, D + 1e-9, 0.08); d = np.arange(DMIN - 0.3, W - 0.5, 0.05)", "u = np.arange(0, LL + 1e-9, 0.08); d = np.arange(DMIN - 0.3, DEEP - 0.5, 0.05)"),
                     ("f(x, np.arange(-0.05, 0.051, 0.01), h).max() for x in np.arange(1.0, D - 1.0, 0.25)", "f(x, FACE, h).max() for x in np.arange(1.0, LL - 1.0, 0.25)")):
        assert src.count(old) == 1, ("fox_far_w.py has changed", old)
        src = src.replace(old, new)
    argv = sys.argv; sys.argv = ["fox_far.py", VILLA, "far20_x"]
    ns = {"__file__": os.path.abspath("sim/lab/fox_far_w.py"), "__name__": "fox_far_w", "FACE": np.arange(-0.35, 0.051, 0.01)}
    exec(compile(src, "fox_far_w_cut", "exec"), ns); sys.argv = argv
    return ns


def new_lines(C3, qa, Ma, Mb):
    """rule-C marks of B with no mark of A within 0.15 m in the same lane: list of (lane position, depth)"""
    A = {}
    for k, p in Ma:
        A.setdefault(k, []).append(p)
    return [(float(qa["u"][k]), float(p)) for k, p in Mb if not any(abs(p - q) <= 0.15 for q in A.get(k, []))]


class Furniture:
    name = "furn"

    def __init__(self):
        self.P = pieces(); self.rows = []; self.walls = []; self.empty = []; self.spots = None; self._fox = None

    def looks(self, side):
        return {"B": furniture_look(self.P)}

    def wanted(self, look, side, starts):
        return set(starts) if look == "B" else set(starts[::4])

    def fake_points(self, look, side):
        pts = []
        for n, p in enumerate(self.P.values()):
            x0, x1, y0, y1 = p["box"]
            u, d = ((x0 + x1) / 2, y0 + 0.02) if side == "front" else ((y0 + y1) / 2, x0 + 0.02)
            if n % 2 == 0:                                   # every other piece answers, the rest must stay empty
                pts.append((u, d, 0.0, -45))
        return pts

    def read(self, st, side, h, dist, files, extent):
        import crane_far_c as C3
        if self._fox is None:
            self._fox = fox_tools()
        ns = self._fox; T, focus = ns["T"], ns["focus"]
        L, deep = extent
        ns["LL"], ns["DEEP"] = L, deep
        boxes = {}
        for look, seed in (("A", 1), ("B", 2)):
            ns["PATH"], ns["SEED_"] = files[look], seed
            boxes[look] = ns["side_boxes"](side)
        S = {look: T.load(files[look], seed) for look, seed in (("A", 1), ("B", 2), ("A2", 3))}
        a, f = S["A"]["a"], S["A"]["f"]
        assert np.allclose(S["A"]["tx"], S["B"]["tx"]) and np.allclose(S["A"]["rx"], S["B"]["rx"])
        u = np.arange(0.0, L + 1e-9, 0.08); d = np.arange(0.3, deep - 0.5, 0.05)
        wa, w2 = np.load(files["A"])["win"], np.load(files["A2"])["win"]
        sub = np.isin(wa, np.unique(w2))
        assert sub.sum() == len(w2)

        def pictures(parts, mask_tx, mask_rx):
            Ps = [T.compress(x, f) for x in parts]; dL, f0 = Ps[0][1], Ps[0][2]
            out = np.zeros((len(parts), len(u), len(d)), np.complex64); every = np.ones(len(mask_tx), bool)
            for i, ui in enumerate(u):
                v = focus([p[0] for p in Ps], dL, f0, mask_tx, mask_rx, a, ui, d, np.zeros(len(d)), every)
                for k in range(len(parts)):
                    out[k, i] = v[k]
            return out

        IA, IB = pictures([S["A"]["H"], S["B"]["H"]], S["A"]["tx"], S["A"]["rx"])
        I2, I1 = pictures([S["A2"]["H"], S["A"]["H"][sub]], S["A2"]["tx"], S["A2"]["rx"])
        P, dL, f0 = T.compress(S["A"]["H"], f); every = np.ones(sub.size, bool)
        ref = np.median([(np.abs(focus([P], dL, f0, S["A"]["tx"], S["A"]["rx"], a, x, ns["FACE"], np.full(len(ns["FACE"]), h), every)[0]) ** 2).max()
                         for x in np.arange(1.0, L - 1.0, 0.25)])
        db = lambda img: 10 * np.log10(np.abs(img) ** 2 / ref + 1e-30)
        maps = dict(level=db(IB - IA), peak=db(IB), A=db(IA), floor=db(I2 - I1))
        q = {look: C3.load(files[look]) for look in ("A", "B")}
        M = {look: C3.lines(q[look], "C") for look in q}
        lines = new_lines(C3, q["A"], M["A"], M["B"])
        for look in q:
            s, w, _, drawn = C3.score(q[look], M[look])
            self.walls.append(f"{side} {h} m, look {look}: true inner wall with a rule-C line {s:.2f}, lines with no wall {w:.2f} of {drawn:.1f} m")
        U, DD = np.meshgrid(u, d, indexing="ij")

        def spot(x0, x1, y0, y1):
            """the piece test at one footprint, on this pass"""
            (u0, u1), (near, far) = ((x0, x1), (y0, y1)) if side == "front" else ((y0, y1), (x0, x1))
            here = (U >= u0 - .2) & (U <= u1 + .2) & (DD >= near - .4) & (DD <= far + .4)
            ring = (U >= u0 - 1.5) & (U <= u1 + 1.5) & (DD >= near - 1.5) & (DD <= far + 1.5) & (DD >= 0.6) & ~((U >= u0 - .4) & (U <= u1 + .4) & (DD >= near - .5) & (DD <= far + .5))
            if not here.any() or not ring.any():
                return None
            boxed = {look: any(abs(b["d"] - near) <= 0.4 and b["b"] >= u0 - 0.4 and b["a"] <= u1 + 0.4 for b in boxes[look]) for look in boxes}
            got = dict(level=round(float(maps["level"][here].max()), 1), peak=round(float(maps["peak"][here].max()), 1), clutter=round(float(np.percentile(maps["A"][ring], 90)), 1),
                       floor=round(float(maps["floor"][here].max()), 1), boxed=boxed["B"], bare=boxed["A"])
            got["passes"] = bool(got["peak"] >= got["clutter"] and got["boxed"] and not got["bare"] and got["level"] - got["floor"] >= 6)
            return got, (u0, u1, near, far)

        for name, p in self.P.items():
            x0, x1, y0, y1 = p["box"]
            got, (u0, u1, near, far) = spot(x0, x1, y0, y1)
            got.update(piece=name, rows=p["rows"], side=side, row=h, x=[x0, x1], y=[y0, y1], line=round(0.1 * sum(u0 - .2 <= x <= u1 + .2 and near - .5 <= z <= far + .5 for x, z in lines), 1))
            self.rows.append(got)
        if self.spots is None:
            self.spots = empty_spots(self.P, deep if side == "front" else L)
        for k, (name, box) in enumerate(self.spots):
            got = spot(*box)
            if got:
                self.empty.append(dict(got[0], spot=k, size_of=name, side=side, row=h, box=box))
        self.walls.append(f"{side} {h} m: {0.1 * len(lines):.1f} m of new rule-C line anywhere in B; boxes A {len(boxes['A'])}, B {len(boxes['B'])}")

    def write(self, st):
        names = list(self.P)
        good = [n for n in names if any(r["passes"] for r in self.rows if r["piece"] == n)]
        read = sorted({r["spot"] for r in self.empty}); false = sorted({r["spot"] for r in self.empty if r["passes"]})
        p0 = (len(false) + 1) / (len(read) + 2); chance = luck(len(good), len(names), p0) if self.rows else 1.0
        verdict = "NOTHING READ" if not self.rows else ("KILLED: luck does as well" if chance > 0.05 else "not killed")
        json.dump(dict(status="made-up" if DRY else "simulated", rays=RAYS, passes=st["done"], left_out=st["left"], rows=self.rows, empty=self.empty, verdict=verdict, chance=chance, walls=self.walls,
                       pieces={n: dict(rows=p["rows"], box=p["box"]) for n, p in self.P.items()}), open(f"{OUT}/beaver_furn.json", "w"))
        out = [f"FURNITURE from 20 m, G502, {'MADE-UP DRY RUN' if DRY else 'SIMULATED'}, rays {RAYS}, AIM {os.environ.get('AIM')} EVEN {os.environ.get('EVEN')} UNION {os.environ.get('UNION')}",
               f"passes read {st['done']}, left out {st['left']}; dB against the house face's echo",
               f"KILL LINE: {verdict}. Pieces passing on some pass {len(good)} of {len(names)}; empty spots passing {len(false)} of {len(read)}; chance of luck doing as well as the pieces {chance:.3f} (killed over 0.05)",
               f"pieces passing: {' '.join(good) or 'none'}",
               f"under the clutter on every pass read (pole rows only): {sum(all(r['peak'] < r['clutter'] for r in self.rows if r['piece'] == n) for n in names) if self.rows else 0} of {len(names)}",
               f"difference over the luck floor by 6 dB or more on some pass: {sum(any(r['level'] - r['floor'] >= 6 for r in self.rows if r['piece'] == n) for n in names)} of {len(names)}",
               ""] + self.walls + ["", "pass        piece               level  peak clutter floor boxed bare line"]
        for r in self.rows:
            out.append(f"{r['side']:5s} {r['row']}  {r['piece']:18s} {r['level']:6.1f} {r['peak']:5.1f} {r['clutter']:6.1f} {r['floor']:6.1f}  {'yes' if r['boxed'] else 'no ':3s}  {'yes' if r['bare'] else 'no ':3s} {r['line']:4.1f}" + ("  PASS" if r["passes"] else ""))
        open(f"{OUT}/beaver_furn.txt", "w").write("\n".join(out) + "\n")
        print("\n".join(out[:7]), flush=True)


if __name__ == "__main__":
    engine(Furniture())
