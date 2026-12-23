"""Garden-wall ghost strips and the two men: what is hidden, and do wrong lines sit at g or 2g? Limits are in docs/debate/NIGHT.md (GARDEN STRIP LIMITS). Simulated, a look; truth only scores.
  /home/hex/ai-bridge/slot.sh python sim/lab/raven_strip.py"""
import sys, io, contextlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_over as O
R, F = O.R, O.F
def inband(d, g, w, two=True): return abs(d - g) <= w or (two and abs(d - 2 * g) <= w)
def raw(q, h, s):
    """lines with draw()'s own ping-pong strip switched off (rule B drops marks within 0.25 m of g and 2g by itself)"""
    old = R.S.B_GHOST; R.S.B_GHOST = -1.; M = R.lines(q, "C", q["lim"]) if q["heard"] else []; R.S.B_GHOST = old; return M
def echo_depth(q, p): return F.V.from_face(q, p) + .15      # lines are drawn 0.15 m nearer than the echo
TOT = np.zeros(9); HID = {}; C = np.zeros((3, 4)); OFF = (-1., -.6, .6, 1.)
for h in ("G501", "G502", "G503", "G504"):
    S = []
    with contextlib.redirect_stdout(io.StringIO()):
        for s in ("front", "back"): q = O.load(h, s); S.append((q, raw(q, h, s)))
    q0 = S[0][0]; G = R.places(dict(q0, W=O.walls(q0, ("ground",))), 0.)
    places = [(k, z) for k, m in enumerate(G) for z in m]
    txt = f"{h}: g {S[0][0]['gap']:.2f} street, {S[1][0]['gap']:.2f} back; ground wall {len(places) * .1:.1f} m"
    for w, two in ((.25, True), (.40, True), (.40, False)):
        a, b = [sum(inband(F.V.from_face(q, z), q["gap"], w, two) for k, z in places) for q, M in S]
        both = sum(all(inband(F.V.from_face(q, z), q["gap"], w, two) for q, M in S) for k, z in places)
        txt += f"\n  +-{w:.2f} {'g and 2g' if two else 'g only '}: hidden from street {a * .1:.1f} m, from back {b * .1:.1f} m, from both {both * .1:.1f} m"
    All = R.places(q0)
    for i, (q, M) in enumerate(S):
        bad = [(k, p) for k, p in M if not any(abs(z - p) <= .3 for z in All[k])]
        n = sum(inband(echo_depth(q, p), q["gap"], .25) for k, p in bad)
        ch = np.mean([sum(inband(echo_depth(q, p), q["gap"] + x, .25) for k, p in bad) for x in OFF])
        TOT[:3] += [len(bad), n, ch]
        txt += f"\n  {('street', 'back')[i]}: {len(M) * .1:.1f} m drawn with the strip kept, wrong {len(bad) * .1:.1f} m, of it at g or 2g {n * .1:.1f} m, chance {ch * .1:.1f} m"
    with contextlib.redirect_stdout(io.StringIO()): cut = [(q, O.lines(q)) for q, M in S]
    rule = []; maybe = 0
    for i, (q, M) in enumerate(S):
        other = cut[1 - i][1]; keep = []
        for k, p in M:
            if not inband(echo_depth(q, p), q["gap"], .25) or any(j == k and abs(r - p) <= .3 for j, r in other): keep.append((k, p))
            else: maybe += 1
        rule.append((q, keep))
    txt += f"\n  marked maybe: {maybe * .1:.1f} m"
    for n, (name, sides) in enumerate((("strip cut (today)", cut), ("strip kept", S), ("two-man rule", rule))):
        hit = 0; P = R.places(dict(q0, W=q0["W"]))
        # union with no strip left out of the walls, so the three are counted against the same walls
        allw = sum(map(len, P)); hit = sum(any(abs(z - p) <= .2 for q, M in sides for j, p in M if j == k) for k, m in enumerate(P) for z in m)
        pool = []
        for q, M in sides:
            new = [(k, p) for k, p in M if not any(j == k and abs(r - p) <= .3 for j, r in pool)]
            pool += new
        wr = sum(not any(abs(z - p) <= .3 for z in P[k]) for k, p in pool); C[n] += [hit, allw, wr, len(pool)]
        txt += f"\n  {name:18s}: shown {hit / allw:.3f}, wrong {wr / max(len(pool), 1):.3f} of {len(pool) * .1:.1f} m"
    print(txt, flush=True)
print(f"all four, both men: wrong {TOT[0] * .1:.1f} m, at g or 2g {TOT[1] * .1:.1f} m, chance {TOT[2] * .1:.1f} m")
for n, name in enumerate(("strip cut (today)", "strip kept", "two-man rule")): print(f"all four {name:18s}: shown {C[n, 0] / C[n, 1]:.3f}, wrong {C[n, 2] / C[n, 3]:.3f} of {C[n, 3] * .1:.1f} m")
