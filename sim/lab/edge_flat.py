"""TEST VARIANT: sim/edge_fix.py plus: no echo from an edge whose two faces lie flat in one plane (a seam inside a wall). Import after the mitsuba variant is set, instead of edge_fix.
What it leaves out: the small true echo where two different materials meet in one plane."""
import inspect, textwrap
import sionna.rt.radio_materials.radio_material as _m
s = textwrap.dedent(inspect.getsource(_m.RadioMaterial._diffraction_matrix))
for a, b in (("d14 = d1 - d4", "d14 = d1 + d4"), ("d23 = d2 - d3", "d23 = d2 + d3"), ("    real = w_out @ real @ w_in\n    imag = w_out @ imag @ w_in\n", "    seam = dr.abs(exterior_angle - dr.pi) < 0.02\n    real = dr.select(seam, mi.Matrix2f(0, 0, 0, 0), w_out @ real @ w_in)\n    imag = dr.select(seam, mi.Matrix2f(0, 0, 0, 0), w_out @ imag @ w_in)\n")): assert s.count(a) == 1, a; s = s.replace(a, b)
exec(compile(s, "edge_flat", "exec"), _m.__dict__); _m.RadioMaterial._diffraction_matrix = _m.__dict__.pop("_diffraction_matrix")
