# Ant: every inner wall 20 cm instead of 10, in the rays AND in the hollow block tables (hollow.py fixes inner blocks at 10 cm, so w["t"] alone does not reach H_hollow).
import inspect, hollow
for w in V.WALLS:
    if w.get("grp") == "in": w["t"] = 0.2
def _patch(fn, pairs):
    s = inspect.getsource(getattr(hollow, fn))
    for a, b in pairs:
        assert s.count(a) == 1, (fn, a); s = s.replace(a, b)
    exec(s, hollow.__dict__)
_patch("draw", [('"10" if kind == "in" else "20"', '"20"'), ('t=.10 if kind == "in" else .20', 't=.20')])
_patch("ratios", [('t = .10 if k == "in" else .20', 't = .20'), ('f"hollow_{villa}_{MODE}.npz"', 'f"hollow_{villa}_{MODE}_in20.npz"')])
