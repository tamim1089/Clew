"""Sionna RT 2.2.1, edge echo of a free rim of a thin sheet: which edge term gets the sheet's reflection R and passage T.
The library multiplies d1 and d4 by R of the lit face and d2 and d3 by -1. Right at both light edges for an opaque sheet, wrong between them for the field along the rim, and the jump at the shadow edge is 1 instead of 1 - T.
EDGE_MIX=1: metal textbook, d1 + d2 + R (d3 + d4), opaque sheet. EDGE_MIX=2: thin slab, (1 - T)(d1 + d2) + R (d3 + d4), T and R from the library's own slab formula, both polarisations.
Only free rims (both faces belong to one flat sheet) change; box corners keep the formula of edge_fix.py. OFF by default. Found 2026-12-22 10:14 (sim/lab/edge_terms.py), checked with sim/lab/edge_smooth.py. Import after the mitsuba variant is set."""
import inspect, os, textwrap
import sionna.rt.radio_materials.radio_material as _m
import edge_fix                                                # first, so that form 0 is the library with the right mirror sign
SWAP = (("d14 = d1 - d4", "d14 = dr.select(rim, d4, d1 + d4); d12 = dr.select(rim, d1 + d2, mi.Complex2f(0.))"), ("d23 = d2 - d3", "d23 = dr.select(rim, d3, d2 + d3)"),
        ("wide_exterior = exterior_angle > dr.pi + phi_prime", "rim = dr.dot(n0_local, nn_local) < -0.999; wide_exterior = (exterior_angle > dr.pi + phi_prime) & ~rim\n    t_te_0, t_tm_0 = itu_coefficients_single_layer_slab(dr.abs(dr.dot(ki_local, n0_local)), eta, self._d, wavelength)[2:]\n    back_ = jones_matrix_rotator(ki_local, e_i_s_0_hat, phi_hat_prime); one_ = PASS\n    s_real = back_ @ mi.Matrix2f(1. - one_ * t_te_0.real, 0, 0, 1. - one_ * t_tm_0.real) @ w_0_in; s_imag = back_ @ mi.Matrix2f(-one_ * t_te_0.imag, 0, 0, -one_ * t_tm_0.imag) @ w_0_in"),
        ("real = r_0_real_d14 + r_n_real_d23", "real = r_0_real_d14 + r_n_real_d23 - (s_real * d12.real - s_imag * d12.imag)"), ("imag = r_0_imag_d14 + r_n_imag_d23", "imag = r_0_imag_d14 + r_n_imag_d23 - (s_imag * d12.real + s_real * d12.imag)"))


def switch(mode):
    C = _m.RadioMaterial; mode = int(mode)
    if not hasattr(C, "_mixed"):
        t = inspect.getsource(_m).split("\n"); a = next(i for i, l in enumerate(t) if l.startswith("    def _diffraction_matrix(")); b = next(i for i in range(a + 2, len(t)) if t[i].startswith(("    def ", "    @"))); s = textwrap.dedent("\n".join(t[a:b]))
        for q, r in SWAP: assert s.count(q) == 1, "Sionna's edge formula changed: run sim/lab/edge_terms.py again"; s = s.replace(q, r)
        C._mixed = {0: C._diffraction_matrix}
        for k in (1, 2): exec(compile(s.replace("PASS", f"{k - 1}."), "edge_mix", "exec"), _m.__dict__); C._mixed[k] = _m.__dict__.pop("_diffraction_matrix")
    C._diffraction_matrix = C._mixed[mode]


if os.environ.get("EDGE_MIX", "0") != "0": switch(os.environ["EDGE_MIX"])
