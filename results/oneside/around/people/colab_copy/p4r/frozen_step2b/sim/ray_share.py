"""Sionna RT finds echo paths by shooting rays; at each surface a ray goes through or bounces at random, in proportion to the power (|T|^2 to |R|^2). Behind a block wall almost no ray survives
through, bounce, through, so most echoes from inside the house were never found (2026-12-22: 200,000 rays found 18 paths that touch inner walls or furniture at G501 back, 2,000,000 found 172).
Here both choices get the same share wherever both exist. The strength of a found path is computed afterwards from the exact coefficients and does not depend on this share (checked in sim/lab/fill_paths.py runs).
RAY_PASS (since 2026-12-22 09:05) = share that goes through where both exist; 0.5 = equal shares. A path that passes n walls and bounces once is followed with chance p^n (1-p): largest at p = n/(n+1), test in sim/lab/pass_share.py.
Import after the mitsuba variant is set. RAY_SHARE=0 = the library's own choice."""
import os
import sionna.rt.radio_materials.radio_material as _m
import drjit as dr, mitsuba as mi
from sionna.rt.constants import InteractionType
P = float(os.environ.get("RAY_PASS", "0.5")); G = float(os.environ.get("RAY_GAMMA", "0"))                    # share proportional to power^G: 0 = equal shares, 1 = the library
if os.environ.get("RAY_SHARE", "1") != "0" and not hasattr(_m.RadioMaterial, "_share_done"):
    _old = _m.RadioMaterial._event_probabilities

    def _event_probabilities(self, r_te, r_tm, t_te, t_tm, enabled_interactions):
        prs, prd, pt, none = _old(self, r_te, r_tm, t_te, t_tm, enabled_interactions)
        both = (prs > 1e-7) & (pt > 1e-7); w = (1 - P) * dr.power(dr.maximum(prs, 1e-7), G); v = P * dr.power(dr.maximum(pt, 1e-7), G); tot = (prs + pt) / (w + v)
        return dr.select(both, w * tot, prs), prd, dr.select(both, v * tot, pt), none
    _m.RadioMaterial._event_probabilities = _event_probabilities; _m.RadioMaterial._share_done = True
