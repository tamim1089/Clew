"""Crow: houses with no person but a swinging curtain and an oscillating fan (both at 1.2 m). Simulated, NEW AND NOT YET RUN (no torch on the laptop). Sizes are assumed, not measured:
curtain -15 dBsm, slow random sway 5 mm rms; fan -15 dBsm, 10 mm at 0.25 Hz (inside the breathing band, the bad case). Same env as people_v4_sum.py; writes the same record fields.
Usage: VILLA=G501 FLOOR=0 T=120 PLACES=32 DRAWS=54 P4ROOT=... OUT3=moving.jsonl python crow_near_moving.py"""
import os, json, itertools
os.environ.setdefault("MOVE", "measured")
import people_v4_run as R4
import numpy as np, torch
Q, PA, E_ = R4.Q, R4.PA, os.environ.get
def main():
    fl = int(E_("FLOOR", 0)); H = R4.SimM(PA.NAME, fl, int(E_("PLACES", 32)))
    mover = lambda hz, pp, sway: dict(cat=False, face=0.0, pp=pp, hz=hz, sway=sway, db=-15.0, lat=np.zeros(3))
    kinds = itertools.cycle([mover(0.3, 0.0, 5.0), mover(0.25, 10.0, 0.0)])          # curtain, fan
    H.make = lambda rng, cat: next(kinds); H.echo = lambda i, b, spot, others, rng, d=None: R4.Sim.echo(H, i, b, spot, others, rng, d)
    with open(E_("OUT3"), "a") as fh:
        for k in range(int(E_("DRAWS", 54))):
            torch.manual_seed(9_000_000 + int(PA.NAME[1:]) * 1000 + k); real, D, C, own = H.draw4(k, 2, 0); found, info = H.find(D, C, 6.0, nmax=16)
            fh.write(json.dumps(dict(status="simulated", villa=PA.NAME, floor=fl, draw=k, case="moving", low=6.0, T=Q.T, people=[], cat=[-9, -9], movers=H.P[real[:2]].round(2).tolist(), found=found, info=info)) + "\n"); fh.flush()
if __name__ == "__main__": main()
