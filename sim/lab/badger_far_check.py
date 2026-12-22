"""Is the 20 m tracer right? G502 west from 20 m outside the garden wall (22.49 m from the face), scene of claude_far_card.py
(run through it, nothing in shared files changed). Simulated.
Windows: facade (3.1 m along, rows 2.3/2.8, base run only) and the same antennas against one plain wall alone ("plain"),
pole (6.7 m along, inner walls behind, rows 2.3/2.8), drone (6.7 m along, antennas 8 m).
pole and drone: base (seed 42, table 2^27, 8e6 rays), seed 43, 4e6 rays, table 2^28, 16e6 rays.

PASS LINES (written before any run):
 - seed 43, table 2^28 and 16e6 rays against base: in every metre of depth from 0.6 to 14.45 m the profile difference is
   22 dB or more under that window's loudest inner echo: pass. Any metre less than 13 dB under: WRONG SCAN. Between:
   marginal. (22 dB is 15 dB under the drawing limit, which sits 7 dB under the loudest inner echo.) 4e6 rays is shown,
   not judged.
 - one plain wall alone in the scene (west wall without windows or concrete, no ground, no garden walls), straight ahead:
   the traced echo within 1 dB of the mirror formula (image path, the block's own reflection, free space at 3.2 GHz as the
   tracer does it). Changed after the dry check: the real facade at 22 m gives -3.5 dB, swinging with frequency, because
   the 2 m Fresnel zone takes in the concrete beam and the beam to the face passes 0.34 m over the garden wall. The real
   facade is shown, not judged. The same comparison on the 1 m scan of this wall gives -0.25 dB.
 - paths: no sender's list full at the first try; the 2^27 table keeps 99 % or more of the paths the 2^28 table keeps.
Profiles are averaged per pair in power, without focusing, so a difference is if anything overstated. Depth is read with
wrap-around, because the range profile repeats every c/df = 37.47 m and the house is 45 to 74 m of path away.

Card: python3 -u sim/lab/badger_far_check.py        Laptop, nothing traced: DRY=1 python sim/lab/badger_far_check.py
"""
import os, sys, time, runpy
import numpy as np
from scipy.signal.windows import blackmanharris
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
C0, VILLA, SIDE, OFF = 299792458.0, "G502", "west", 20
T = [("facade", (2.3, 2.8), 3.1), ("pole", (2.3, 2.8), 6.7), ("drone", (8.0,), 6.7)]
RUNS = [("base", 42, 2**27, 8_000_000), ("seed 43", 43, 2**27, 8_000_000), ("4e6 rays", 42, 2**27, 4_000_000),
        ("table 2^28", 42, 2**28, 8_000_000), ("16e6 rays", 42, 2**27, 16_000_000)]       # the memory-heavy two last
Z = np.arange(-.3, 14.45, .01)          # the focusing stops at 14.45 m; past it the antenna leakage folds in (37.47 m later)
BINS = [("face", -.3, .6), ("0.6-1", .6, 1.)] + [(f"{k}-{k + 1}", k, k + 1) for k in range(1, 14)] + [("14+", 14, 14.45)]
OUT, LINES = {}, []
SAVE = "/content/neon_out/badger_far_check"


def say(x=""):
    print(x, flush=True); LINES.append(x)


class Done(Exception):
    pass


def plain_scene(K):
    """The west wall alone, block only: no windows, no concrete, no ground, no other wall. Same file format as K.build()."""
    V = K.V; w = next(w for w in V.WALLS if w["name"] == "west")
    d = os.path.join(K.DATA, "scene_badger_plain_wall"); os.makedirs(os.path.join(d, "meshes"), exist_ok=True)
    name = f"wall_out_y_{w['t']:.2f}"
    K.write_ply(os.path.join(d, "meshes", name + ".ply"), [K.quad_y(w["a"], w["b"], w["at"], *w["z"])])
    xml = ('<scene version="2.1.0">\n<bsdf type="itu-radio-material" id="ph"><string name="type" value="wood"/><float name="thickness" value="0.03"/></bsdf>\n'
           f'<shape type="ply" id="{name}"><string name="filename" value="meshes/{name}.ply"/><boolean name="face_normals" value="true"/><ref id="ph" name="bsdf"/></shape>\n</scene>')
    p = os.path.join(d, "scene.xml"); open(p, "w").write(xml)
    return p, {name: dict(mat="hollow_block", t=w["t"], eps=V.HB_EPS * V.EPSF.get("out", 1.0), axis="y", grp="out")}


def trace(K, label, scene, th, rh, pairs, runs):
    local = lambda p: np.c_[p[:, 1], p[:, 0], p[:, 2]]                                    # along, out (negative), height
    keep = OUT[label] = dict(tx=local(th[[j for _, j in pairs]]), rx=local(rh[[i for i, _ in pairs]]), freqs=np.asarray(K.FREQS, float),
                             es=float(K.ELEMENT_SCALE), dist=float(-th[0, 0]), run={})
    seed0, table0 = K.SEED, K.SPEC_TABLE
    for name, seed, table, rays in runs:
        K.SEED, K.SPEC_TABLE = seed, table; K.PATH_COUNT.clear(); t = time.time()
        try:
            _, n = K.run_split(*scene, [(*p, "p") for p in th], [(*p, "p") for p in rh], 8, rays)
        except Exception as e:
            say(f"  {label} {name}: FAILED, {type(e).__name__}: {str(e)[:150]}"); continue
        room = K.MAX_PATHS or rays + 1_000_000
        r = keep["run"][name] = dict(H=(np.array([K.H_HOLLOW[i, j] for i, j in pairs]) * K.ELEMENT_SCALE).astype(np.complex64), paths=int(n),
                                     wanted=max(w for w, _ in K.PATH_COUNT), full=sum(w >= room for w, _ in K.PATH_COUNT))
        say(f"  traced {label} {name}: {r['paths']:,} paths kept, most wanted by one sender {r['wanted']:,}, lists full at first try {r['full']}, {time.time() - t:.1f} s")
        save()
    K.SEED, K.SPEC_TABLE = seed0, table0
    return keep


def save():
    np.savez_compressed(SAVE + ".npz", **{f"{n}|{r}|H": x["H"] for n, k in OUT.items() for r, x in k["run"].items()},
                        **{f"{n}|{q}": k[q] for n, k in OUT.items() for q in ("tx", "rx", "freqs", "dist")})
    open(SAVE + ".txt", "w").write("\n".join(LINES) + "\n")


def probe(K, xml, objs, th, rh):
    """Takes the place of K.run_split in the scan loop: traces only the chosen windows, every other one returns zeros."""
    th, rh = np.asarray(th, float), np.asarray(rh, float)
    zs, along = tuple(sorted({round(float(z), 2) for z in th[:, 2]})), float(th[0, 1])     # west: house y is along the wall
    hit = next((t for t in T if t[1] == zs and abs(t[2] - along) < .01), None)
    zero = np.zeros((len(rh), len(th), len(K.FREQS)), np.complex64)
    if hit is None:
        K.H_HOLLOW = zero; return zero, 0
    pairs = [(i, j) for i in range(len(rh)) for j in range(len(th)) if abs(rh[i, 1] - th[j, 1]) <= K.PANEL_W + 1e-9]
    if hit[0] == "facade":                                                            # first the same antennas, one plain wall
        for label, scene, text, judge in (("plain", plain_scene(K), "one plain wall alone", True), ("facade", (xml, objs), "the real facade", False)):
            k = trace(K, label, scene, th, rh, pairs, RUNS[:1])
            if "base" not in k["run"]:
                continue
            if getattr(K, "fake", False):
                R = r_block(k["freqs"])
            else:
                import hollow
                R = hollow.ratios(K)["out"][2][:, 0]
                say(f"  block reflection: the tracer's table against this script's own, largest gap {np.abs(R - r_block(k['freqs'])).max():.4f}")
            say(f"{text}, straight ahead:"); mirror(k["run"]["base"]["H"], k["tx"], k["rx"], k["freqs"], k["dist"], k["es"], R, judge)
    else:
        report(hit[0], trace(K, hit[0], (xml, objs), th, rh, pairs, RUNS))
    save(); K.H_HOLLOW = zero
    if hit == T[-1]:
        raise Done
    return zero, 0


def prof(H, tx, rx, f, dist):
    """Mean over pairs of |range profile|^2 at depth Z behind the face (path = face path + 2 depth), wrapped at c/df."""
    w = blackmanharris(len(f)); n = 8192; dL = C0 / (n * (f[1] - f[0]))
    P = np.abs(np.fft.ifft(H * (w / w.mean()), n=n, axis=1)) ** 2
    d0 = np.sqrt((rx[:, 0] - tx[:, 0]) ** 2 + (rx[:, 2] - tx[:, 2]) ** 2 + (2 * dist) ** 2)
    i = ((d0[:, None] + 2 * Z[None]) / dL) % n; i0 = i.astype(int) % n; a = i - np.floor(i)
    return ((1 - a) * np.take_along_axis(P, i0, 1) + a * np.take_along_axis(P, (i0 + 1) % n, 1)).mean(0)


def r_block(f):
    """The outer block's reflection straight ahead, the same calls hollow.ratios() makes (angle 0)."""
    import hollow, block_shape as B, villa as V
    L, p = hollow.draw("out", VILLA, V.HARD_INFO.get("damp_db", 0.))
    f2 = f[::2] if len(f) % 2 else f
    v = np.array([B.layers([(d, [(w, e(q)) for w, e in cc]) for d, cc in L], q, p["period"], 0., N=6)[0] for q in f2]).conj()
    return np.interp(f, f2, v.real) + 1j * np.interp(f, f2, v.imag)


def mirror(H, tx, rx, f, dist, es, R, judge):
    """Face echo against the mirror formula, per tone, for level pairs at 2.3 m: the echo is cut out in time (0.6 m of path
    around the face) so that nothing later is counted."""
    m = (np.abs(tx[:, 2] - 2.3) < .01) & (np.abs(rx[:, 2] - 2.3) < .01); tx, rx, H = tx[m], rx[m], H[m]
    d0 = np.sqrt((rx[:, 0] - tx[:, 0]) ** 2 + (2 * dist) ** 2)
    free = es * 10 ** .8 * (C0 / 3.2e9) / (4 * np.pi * d0)
    n = 8192; dL = C0 / (n * (f[1] - f[0])); P = np.fft.ifft(H, n=n, axis=1); L = np.arange(n) * dL
    gate = np.abs((L[None] - d0[:, None] - .2 + n * dL / 2) % (n * dL) - n * dL / 2) < .6
    seen = np.median(np.abs(np.fft.fft(P * gate, axis=1)[:, :len(f)]) / free[:, None], 0)
    db = 20 * np.log10(seen / np.abs(R))
    say(f"  {len(H)} pairs: face reflection seen {np.median(seen):.3f}, block formula {np.median(np.abs(R)):.3f}, difference per tone {np.median(db):+.2f} dB "
        f"(10 to 90 % {np.percentile(db, 10):+.1f} to {np.percentile(db, 90):+.1f})" + (f" -> {'PASS' if abs(np.median(db)) <= 1 else 'FAIL'}" if judge else " (shown, not judged)"))


def report(name, k):
    if "base" not in k["run"]:
        say(f"{name}: no base run"); return
    b = k["run"]["base"]; P = prof(b["H"], k["tx"], k["rx"], k["freqs"], k["dist"]); inner = P[Z >= .6]; ref = inner.max(); face = P[(Z >= -.15) & (Z <= .25)].max()
    say(f"\n{name}: {len(b['H'])} pairs, loudest inner echo {10 * np.log10(ref / face):.1f} dB under the face echo, at {Z[Z >= .6][inner.argmax()]:.2f} m depth")
    say("  difference from base, dB under the loudest inner echo, per metre of depth")
    say("  " + "".ljust(11) + " ".join(f"{n:>6s}" for n, *_ in BINS))
    for run, r in k["run"].items():
        if run == "base": continue
        D = prof(r["H"] - b["H"], k["tx"], k["rx"], k["freqs"], k["dist"])
        v = [10 * np.log10(D[(Z >= lo) & (Z < hi)].max() / ref + 1e-30) for _, lo, hi in BINS]; worst = max(v[1:])
        verdict = "shown" if run.startswith("4e6") else "PASS" if worst <= -22 else "WRONG SCAN" if worst > -13 else "marginal"
        say("  " + run.ljust(11) + " ".join(f"{x:6.0f}" for x in v) + f"   worst {worst:.0f} -> {verdict}")
    say("  paths: " + "; ".join(f"{n} {r['paths']:,}" for n, r in k["run"].items()) + f"; lists full at first try: {sum(r['full'] for r in k['run'].values())}")
    if "table 2^28" in k["run"]:
        lost = 1 - b["paths"] / k["run"]["table 2^28"]["paths"]
        say(f"  lost to the 2^27 table: {100 * lost:.2f} % of the paths -> {'PASS' if lost <= .01 else 'FAIL'}")
    say()


if __name__ == "__main__":
    dry = os.environ.get("DRY") == "1"
    say(__doc__.split("PASS LINES")[1].split("Card:")[0].join(["PASS LINES", ""]))
    argv, sys.argv, was = sys.argv, ["claude_far_card.py", VILLA, SIDE, str(OFF), "check"], os.environ.get("DRY")
    os.environ["DRY"] = "1"; C = runpy.run_path(os.path.join(HERE, "claude_far_card.py")); sys.argv = argv
    os.environ.pop("DRY") if was is None else os.environ.__setitem__("DRY", was)
    s, dist = C["s"], C["dist"]
    a = 'h_, _ = K.run_split(xml, objs, [(*p, "p") for p in th], [(*p, "p") for p in rh], 8, int(rays))'
    assert s.count(a) == 1, "the scan loop has changed"; s = s.replace(a, "h_, _ = PROBE(K, xml, objs, th, rh)")
    g = dict(__name__="far_check", __file__=os.path.join(HERE, "neon_hood_test.py"), PROBE=probe); exec(compile(s, "far_check_scan", "exec"), g)
    if not dry:
        t0 = time.time(); os.makedirs(os.path.dirname(SAVE), exist_ok=True)
        try:
            g["trace_hood_side"](VILLA, SIDE, dist, 40.0, rays=8_000_000, rows_list=((2.3, 2.8), (8.0,)), tag_extra="check", mode="far")
        except Done:
            pass
        say(f"whole job {time.time() - t0:.0f} s; windows traced: {list(OUT)}"); save()
        assert len(OUT) == len(T) + 1, "a window was not found"
    else:
        os.environ.update(ELEMENT="tr38901", HOLLOW="1", VILLA=VILLA, HARD="1", SIDE=SIDE)
        import walk_hollow as K, around_hollow as A
        end = A.DEPTH + 1.5; FREQS = np.asarray(K.FREQS, float); SAVE = os.path.join(os.environ.get("DRY_DIR", "/tmp/badger_dry"), "dry")
        os.makedirs(os.path.dirname(SAVE), exist_ok=True)

        class FakeK:
            V, write_ply, quad_y, DATA, fake = K.V, staticmethod(K.write_ply), staticmethod(K.quad_y), os.path.dirname(SAVE), True
            FREQS, PANEL_W, SEED, SPEC_TABLE, PATH_COUNT, ELEMENT_SCALE, MAX_PATHS, H_HOLLOW = K.FREQS, K.PANEL_W, 42, 2**27, [], K.ELEMENT_SCALE, 8388608, None

            def run_split(xml, objs, txw, rxw, depth, rays):
                rng = np.random.default_rng(int(FakeK.SEED + rays % 97))
                FakeK.H_HOLLOW = (rng.standard_normal((len(rxw), len(txw), len(FREQS))) * 1e-3).astype(np.complex64); FakeK.PATH_COUNT.append((5_000_000, 8388608))
                return FakeK.H_HOLLOW, 1000

        say("DRY: fake random echoes, only the code path is tested")
        try:
            for rows in ((2.3, 2.8), (8.0,)):
                tx = [(x, -float(dist), z) for z in rows for x in np.arange(-0.5, end - 1.0, K.TX_DX)]
                rx = [(x, -float(dist), z) for z in rows for x in np.arange(-0.5 + K.RX_DX / 2, end - 1.0, K.RX_DX)]
                for ax in np.arange(-0.5, end - 1.0, .4):
                    t = [p for p in tx if ax - 1e-9 <= p[0] < ax + .4 - 1e-9]
                    r = [p for p in rx if any(abs(p[0] - q[0]) <= K.PANEL_W + 1e-9 for q in t)]
                    if t:
                        probe(FakeK, None, None, A.to_house(SIDE, t), A.to_house(SIDE, r))
        except Done:
            pass
        say(f"DRY: windows found {list(OUT)}; pairs {[len(k['tx']) for k in OUT.values()]}")
        say("\nDRY, real numbers: the far pole file of the card (rows 2.3/2.8), mirror check and loudest inner echo")
        q = np.load(os.path.join(os.path.dirname(os.path.dirname(HERE)), "results/neon/raw_hollow_G502_west_far20_pole.npz"))
        tx, rx, f, H = q["tx"].astype(float), q["rx"].astype(float), q["freqs"].astype(float), q["H_hollow"]
        for name, _, along in T[:2]:
            m = (np.abs(tx[:, 0] - along) < .01) & (np.abs(rx[:, 0] - tx[:, 0]) <= K.PANEL_W + 1e-9)
            P = prof(H[m], tx[m], rx[m], f, float(q["dist"])); inner = P[Z >= .6]; face = P[(Z >= -.15) & (Z <= .25)].max()
            say(f"  {name} window, {m.sum()} pairs: loudest inner echo {10 * np.log10(inner.max() / face):.1f} dB under the face, at {Z[Z >= .6][inner.argmax()]:.2f} m")
            if name == "facade":
                mirror(H[m], tx[m], rx[m], f, float(q["dist"]), K.ELEMENT_SCALE, r_block(f), False)
