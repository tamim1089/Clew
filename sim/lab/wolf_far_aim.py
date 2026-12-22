"""Wolf: the far people trace with aimed rays (sim/aim_rays.py, AIM=0.9) at 8 million rays. wolf_people_far.py is used unchanged.
UNION turns per window with other random numbers (aim_rays.turn), EVEN=1, repeats out by fast_sum.drop_repeats before seams and rims. TOP=300.
Modes: convtrace <work> a|b (seed 42 | 43) | converge <work> (exit 1 = stop: the frozen line) | trace <work> | lynxbody <work> (places x 12 and 28 on the front, own file) | lynxwall <out> (lynx_split_trace.py: unit to unit, wall echoes)."""
import os, sys, runpy, numpy as np, wolf_people_far as W
TURNS_BLOCK = """    many = []
    for turn in range(int(os.environ.get("UNION", "1"))):
        import aim_rays; aim_rays.turn(turn, SEED)
        while True:
            paths = PathSolver()(sc, max_depth=depth, samples_per_src=rays, los=False, specular_reflection=True,
                                 refraction=True, diffuse_reflection=False, diffraction=DIFFRACTION, edge_diffraction=edge_diffraction and DIFFRACTION,
                                 synthetic_array=True, seed=SEED + 1000 * turn, max_num_paths_per_src=room)
            want = int(np.max(np.array(SBCandidateGenerator._counted)))
            if want < room or os.environ.get("PATH_RETRY", "1") == "0": break
            room = int(want * 1.1) + 1000
        PATH_COUNT.append((want, room))
        a, tau = paths.cir(normalize_delays=False, out_type="numpy")
        nrx, ntx = len(rxw), len(txw); npol = 2 if POL == "VH" else 1
        a = np.asarray(a).reshape(nrx, npol, ntx, npol, -1); a = np.stack([a[:, q, :, q] for q in range(npol)], -2)
        tau = np.asarray(tau).reshape(nrx, ntx, -1)
        many.append((a, tau, np.asarray(paths.valid.numpy()).reshape(nrx, ntx, -1).astype(bool), np.asarray(paths.interactions.numpy()).reshape(-1, nrx, ntx, tau.shape[-1]),
                     np.asarray(paths.vertices.numpy()).reshape(-1, nrx, ntx, tau.shape[-1], 3), np.asarray(paths.objects.numpy()).reshape(-1, nrx, ntx, tau.shape[-1]),
                     np.asarray(paths.primitives.numpy()).reshape(-1, nrx, ntx, tau.shape[-1])))
    a, tau, valid, inter, verts, objects, prims = (np.concatenate([m[k] for m in many], -2 if k == 4 else -1) for k in range(7))
    found = int(valid.sum()); rim_pairs._S["prims"] = prims; valid = fast_sum.drop_repeats(tau, valid, inter, verts, objects, prims)          # before seams and rims
    if not getattr(PathSolver, "_said", False): PathSolver._said = True; print(f"joined turns {len(many)}: {found} paths in, {int(valid.sum())} kept", flush=True)
    del many
"""
def patched(src):
    a = src.index("    while True:\n        paths = PathSolver()("); b = src.index("    import seams "); return src[:a] + TURNS_BLOCK + src[b:]
def install():
    """walk.run_window with several turns joined before seams and rims, as walk_hollow.run_window does it. walk.py itself stays as it is."""
    import inspect, walk as K
    if getattr(K, "_joined", False): return
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "walk_join_rw.py"); open(path, "w").write(patched(inspect.getsource(K.run_window))); exec(compile(open(path).read(), path, "exec"), K.__dict__); K._joined = True
def aim():
    assert os.environ.get("AIM") and os.environ.get("EVEN") == "1", "set AIM and EVEN=1"
    import sionna.rt, aim_rays          # after the villa is loaded and the mitsuba variant is set
    assert aim_rays.S > 0 and sionna.rt.RadioMaterial._even_done; install()
old = W.setup
def setup():
    PP = old(); aim(); return PP
W.setup = setup
W.CONV = (("a", 8000000, 42), ("b", 8000000, 43))
def converge(work):
    """Seed 42 against 43 at the two places past one end (the main case) and the back middle. Standing is printed first, for the reader. The gate is the frozen one, on the sitting echo:
    under 1 dB in the middle and under 3 dB for 9 in 10, and 9 in 10 with a path. Anything else stops."""
    S = {tag: W.load(f"{work}/conv_slim_{tag}.npz") for tag in ("a", "b")}; lines = []
    for post in ("standing", "sitting"):
        E = {tag: np.array([np.sum(np.abs(W.echo(S[tag], st, b, W.body(np.random.default_rng(5), post, -11.0), W.patterns())) ** 2) for st in range(len(S[tag]["ant"])) for b in range(len(S[tag]["P"]))]) for tag in S}
        seen = (E["a"] > 0) & (E["b"] > 0); d = np.abs(10 * np.log10(E["a"][seen] / E["b"][seen])); m, q = float(np.median(d)), float(np.quantile(d, .9)); ok = m < 1 and q < 3 and seen.mean() > .9
        lines.append(f"{os.environ['UNION']} turns, AIM {os.environ['AIM']}, EVEN 1, seed 42 against 43, {post}: {m:.2f} dB in the middle, {q:.2f} dB for 9 in 10, {int((~seen).sum())} of {len(seen)} without a path: {'PASS' if ok else 'STOP' if post == 'sitting' else 'over the line'}\n")
    open(f"{work}/converge_G501.txt", "w").write("".join(lines)); print("".join(lines), flush=True); sys.exit(0 if ok else 1)
def convstops(work, tag):
    PP = setup(); PP.STOPS = [("front", 12.0), ("front", 28.0), PP.STOPS[4]]; _, PP.RAYS, PP.W.SEED = next(c for c in W.CONV if c[0] == tag); PP.OUTDIR = f"{work}/conv_{tag}"; PP.main(); W.slim_of(PP.OUTDIR, work, tag)
def lynxbody(work):
    PP = setup(); PP.STOPS = [("front", 12.0), ("front", 28.0)]; v = os.environ["VILLA"]; PP.OUTDIR = f"{work}/full_lynx_{v}"; PP.main(); W.slim(f"{PP.OUTDIR}/paths_{v}_0.npz", f"{work}/slim_lynx_{v}.npz")
def lynxscore(folder, out):
    """Main case, laptop: both units toward one end, one place each, each listening to itself. Minutes 6 and 24 here are 2 and 8 real minutes at that one place. Then: lynxtable."""
    d = os.path.dirname(os.path.abspath(out)) + "/lynx_as_slim"; os.makedirs(d, exist_ok=True)
    for v in W.VILLAS: os.path.exists(f"{d}/slim_{v}.npz") or os.symlink(os.path.abspath(f"{folder}/slim_lynx_{v}.npz"), f"{d}/slim_{v}.npz")
    W.UNITS = {k: (0,) for k in ("front", "back", "west", "east", "opposite", "neighbouring")}; W.MINUTES = (6, 24); W.score(d, out)
def lynxtable(out):
    import io, contextlib
    W.MINUTES = (6, 24); b = io.StringIO()
    with contextlib.redirect_stdout(b): W.table(out)
    L = b.getvalue().split("\n"); print("BOTH UNITS TOWARD ONE END, one place each, 2.8 and 6 m, SIMULATED"); print("\n".join(L[1:3]))
    for l in L:
        if "| two opposite |" in l: print(l.replace("| 6 |", "| 2 |").replace("| 24 |", "| 8 |").replace("two opposite", "both toward one end"))
def lynxwall(out):
    import people_v4_paths; aim(); sys.argv = ["lynx_split_trace.py", out]; runpy.run_module("lynx_split_trace", run_name="__main__")
if __name__ == "__main__":
    dict(convtrace=convstops, converge=converge, trace=W.trace, lynxbody=lynxbody, lynxwall=lynxwall, lynxscore=lynxscore, lynxtable=lynxtable)[sys.argv[1]](*sys.argv[2:])
