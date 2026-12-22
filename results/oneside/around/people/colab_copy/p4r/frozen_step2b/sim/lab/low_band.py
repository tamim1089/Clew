"""around.py in a lower band with everything else the same (simulated): F0 to F1 GHz, the wall loss taken at the middle of the band. NF tones as before, so the same listening time.
What changes: the block loses less (villa.hb_sigma), a wall echo at the same antenna gain is stronger by 20 log10 of the wavelength ratio, and 1 GHz of band gives three times coarser depth than 3.2 GHz.
What is not in it: water absorbs less at low frequency (damp is a fixed conductivity here), larger antennas for the same gain, radio noise from outside.
Usage: BAND=0.6,1.6 OUTX=_low VILLA=G112 HARD=1 python low_band.py west"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]; lo, hi = (float(q) * 1e9 for q in os.environ["BAND"].split(","))
s = open(os.path.join(HERE, "..", "walk.py")).read()
for a, b in (("F0, F1, NF = 1.6e9, 4.8e9, 401", f"F0, F1, NF = {lo}, {hi}, 401"), ("FC = 3.2e9", f"FC = {(lo + hi) / 2}")): assert s.count(a) == 1, a; s = s.replace(a, b)
import types
m = types.ModuleType("walk"); m.__file__ = os.path.join(HERE, "..", "walk.py"); sys.modules["walk"] = m; exec(compile(s, m.__file__, "exec"), m.__dict__)
V, r = m.V, (((lo + hi) / 2) / 3.2e9) ** m.V.HB_D; blk, wet = V.HARD_INFO["block_db"], V.HARD_INFO["damp_db"]       # the block part of the loss follows the measured slope (NIST IR 6055 fit), the damp part stays: a cautious choice
for q in V.HB_SIG: V.HB_SIG[q] *= r if q == "in" else (blk * r + wet) / (blk + wet)
g = open(os.path.join(HERE, "around.py")).read(); sys.argv = ["around.py", "trace", sys.argv[1]]; exec(compile(g, os.path.join(HERE, "around.py"), "exec"), dict(__name__="__main__", __file__=os.path.join(HERE, "around.py")))
