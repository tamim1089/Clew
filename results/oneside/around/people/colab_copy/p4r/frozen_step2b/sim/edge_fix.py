"""Sionna RT 2.2.1 gives the mirror part of an edge echo the wrong sign: next to an edge the total jumps from 1.46 to -0.50 instead of passing 0.5 smoothly, so small faces echo like endless mirrors.
Measured with sim/lab/facet_sign.py and sim/lab/facet_sheet.py (results/oneside/around/facet). The straight-through part is right and stays. EDGE_FIX=0 gives the library's own formula. Import after the mitsuba variant is set."""
import inspect, os, textwrap
import sionna.rt.radio_materials.radio_material as _m


def on():
    f = _m.RadioMaterial._diffraction_matrix; s = textwrap.dedent(inspect.getsource(f)); old = ("d14 = d1 - d4", "d23 = d2 - d3")
    assert all(s.count(q) == 1 for q in old), "Sionna's edge formula changed: run sim/lab/facet_sheet.py again"
    for q in old: s = s.replace(q, q.replace(" - ", " + "))
    exec(compile(s, "edge_fix", "exec"), _m.__dict__); _m.RadioMaterial._diffraction_matrix = _m.__dict__.pop("_diffraction_matrix")


if os.environ.get("EDGE_FIX", "1") == "1": on()
