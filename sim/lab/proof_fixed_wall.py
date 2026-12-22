"""How much of the wall score rests on the focusing knowing each house's own outer wall? Simulated.
The focusing takes permittivity and thickness from the house file. Here one fixed wall replaces them for every house:
0.20 m and the middle permittivity of the 24 drawn blocks (from each block's through delay, 1.6 to 4.8 GHz), then 3.5
and the 24's lowest and highest. Detection, -32.5 dB and both drawing rules are unchanged.
  python sim/lab/proof_fixed_wall.py G502"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_factory as F, proof_edge_rule as E, crane_controls as C, block_shape as B, hollow as Q  # order: Crane first

C0, f = 299792458., np.arange(1.6e9, 4.81e9, .05e9)


def eff_eps(layers, p):
    t = np.array([B.layers([(th, [(w, e(x)) for w, e in c]) for th, c in layers], x, p["period"], N=6)[1] for x in f])
    path = abs(np.polyfit(2 * np.pi * f, np.unwrap(np.angle(t)), 1)[0]) * C0
    return float((1 + (path - (p["t"] + 2 * p["plaster"])) / .2) ** 2)


blocks = [eff_eps(*Q.draw("out", f"test{n}", 0.)) for n in range(24)]
assert abs(eff_eps([(.2, [(1., lambda x: 4.0 + 0j)])], dict(period=.2, t=.2, plaster=0)) - 4) < .05, "delay method wrong on a solid slab"
MID, LOW, HIGH = float(np.median(blocks)), min(blocks), max(blocks)
OLD = F.ns["focus_side_fullband"]
A_, B_ = 'eps_out = V.HB_EPS * V.EPSF.get("out", 1.0)', "t_out = V.EXT_T"
assert F.src.count(A_) == 1 and F.src.count(B_) == 1


def use(eps):
    if eps is None:
        F.ns["focus_side_fullband"] = OLD; return
    ns = dict(F.ns); exec(F.src.replace(A_, f"eps_out = {eps!r}").replace(B_, "t_out = 0.20"), ns); F.ns["focus_side_fullband"] = ns["focus_side_fullband"]


if __name__ == "__main__":
    house = sys.argv[1]; walls = C.plan(house)
    import villa as V
    print(f"24 blocks: middle {MID:.2f}, lowest {LOW:.2f}, highest {HIGH:.2f} | {house} own slab value {V.HB_EPS * V.EPSF.get('out', 1.0):.2f}, its own drawn block {eff_eps(*Q.draw('out', house, 0.)):.2f}")
    for name, eps in (("house's own", None), ("fixed middle", MID), ("fixed 3.5", 3.5), ("fixed lowest", LOW), ("fixed highest", HIGH)):
        use(eps); u, v, (Aw, Ae) = E.sides(house); out = []
        for edge in (False, True):
            s, w, d = E.score(u, walls, E.marks(u, v, Aw, Ae, edge)); out.append(f"{'edge' if edge else 'peak'} {s:.2f}/{w:.2f}")
        print(f"  {name:14s} shown/wrong: {out[0]} | {out[1]}", flush=True)
