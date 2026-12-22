"""Bee: the frozen wall rules on a house of any width. No rule, limit or score line is changed: only the 15 m house width in the
focusing and map code is replaced by the house's true width, in memory. On a 15.0 m house the patched code is the frozen code.
  python sim/lab/bee_score_real.py walls G501 R01 ...      west+east (claude_wall_rule.py), and with FB=1 also front+back (claude_wall_rule_fb.py); FB is opt-in so a once-only test is not run by accident
  python sim/lab/bee_score_real.py fox run <villa> <dir>   fox_box.py, same arguments
Maps are cached in $MAPS (default: a folder of its own, so no map of the frozen scripts is reused)."""
import os, sys, hashlib, linecache, runpy
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
os.environ.setdefault("MAPS", "/tmp/claude-1000/s/314614984985/scratchpad/bee/rs/maps"); os.makedirs(os.environ["MAPS"], exist_ok=True)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import numpy as np, bee_real

W = '(V.OUT["width"] if V.OUT else 15.0)'
PATCH = {
    "neon_hood_reconstruct": [('L_side = 15.0 if side in ("back", "front") else Dp', f'L_side = {W} if side in ("back", "front") else Dp'),
                              ('L_depth = Dp if side in ("back", "front") else 15.0', f'L_depth = Dp if side in ("back", "front") else {W}')],
    "proof_edge_rule": [("v = np.arange(.6, 15. - .6, .03)", f"v = np.arange(.6, {W} - .6, .03)"), ('15. - v if side == "east" else v', f'{W} - v if side == "east" else v')],
    "crane_factory": [("v = np.arange(.6, 15. - .6, .03)", f"v = np.arange(.6, {W} - .6, .03)"), ('15. - v if s == "east" else v', f'{W} - v if s == "east" else v')],
    "claude_wall_rule_fb": [("u = np.arange(.5, 14.5, .1)", f"u = np.arange(.5, {W} - .5, .1)")],
}


class _Loader(bee_real._Loader):
    """As in bee_real, and inspect.getsource (used by crane_factory) is given the patched text, not the file on disk."""
    def exec_module(self, m):
        path, src = bee_real._patched(m.__name__, bee_real.PATCH[m.__name__]); m.__file__ = path
        folder = os.path.join(os.environ["MAPS"], "patched"); os.makedirs(folder, exist_ok=True); copy = os.path.join(folder, m.__name__ + ".py")
        with open(copy + f".{os.getpid()}", "w") as f: f.write(src)
        os.replace(copy + f".{os.getpid()}", copy); linecache.checkcache(copy); exec(compile(src, copy, "exec"), m.__dict__)

def install():
    bee_real.PATCH.update(PATCH); sys.modules.setdefault("bee_real", bee_real); sys.meta_path.insert(0, _Loader())


def walls(h):
    import claude_wall_rule as R, claude_own_level as O, proof_edge_rule as E, crane_controls as C
    assert hashlib.sha256(open(os.path.join(HERE, "claude_wall_rule.py"), "rb").read()).hexdigest()[:16] == "93b795336bb97c44"
    u, v, Aw, Ae = O.maps(h); plan = C.plan(h); lim, M = R.draw(u, v, Aw, Ae); s, w, d = E.score(u, plan, M); a, b = (E.score(u, plan, M, m)[0] for m in (1., 2.5))
    print(f"{h} front-to-back: limit {lim:.1f} dB, shown {s:.2f} wrong {w:.2f}, {d:.1f} m drawn; walls moved 1.0 m {a:.2f}, 2.5 m {b:.2f}: {'ALIVE' if s >= .5 and w <= .3 and max(a, b) < s / 2 else 'DEAD'}", flush=True)
    import villa as V
    if V.OUT and "rooms" in V.OUT:                                   # not part of the frozen rule: an L-shaped house has outer walls inside the box
        step = [q for q in V.WALLS if q["z"][0] < .1 and q.get("outer") and q["name"] not in ("facade", "back", "west", "east")]
        print(f"{h}   extra, not the rule: with the stepped outer walls counted as walls too, shown/wrong {E.score(u, plan + step, M)[0]:.2f}/{E.score(u, plan + step, M)[1]:.2f}", flush=True)
    if os.environ.get("FB") == "1" and all(os.path.exists(f"results/neon/raw_hollow_{h}_{s}_d100_noext_fb40.npz") for s in ("front", "back")):
        import claude_wall_rule_fb as F
        u, v, a, b = F.maps(h); plan = [q for q in C.plan(h) if q["axis"] == "x"]; lim, M = R.draw(u, v, a, b); s, w, t, d, _ = F.score(u, plan, M); m = [F.score(u, plan, M, z)[0] for z in (1., 2.5)]
        print(f"{h} left-to-right: limit {lim:.1f} dB, shown {s:.2f} of {t:.1f} m, wrong {w:.2f} of {d:.1f} m drawn; moved 1.0 m {m[0]:.2f}, 2.5 m {m[1]:.2f}: {'ALIVE' if s >= .5 and w <= .3 and max(m) < s / 2 else 'DEAD'}", flush=True)


if __name__ == "__main__":
    os.chdir(ROOT); install()
    if sys.argv[1] == "walls":
        for h in sys.argv[2:]: walls(h)
    elif sys.argv[1] == "fox":
        sys.argv = [os.path.join(HERE, "fox_box.py")] + sys.argv[2:]; runpy.run_path(sys.argv[0], run_name="__main__")
