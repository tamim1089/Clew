"""TEST VARIANT, not used by the scans: edge echo with the weights of each part as they should be for a sheet.
straight-through parts d1, d2: T - 1 (what the sheet takes away), mirror parts d3, d4: the reflection R. Library: d1, d4 with R of the lit face, d2, d3 with -1 (dark other face), mirror sign wrong. sim/edge_fix.py: signs right, weights as in the library.
THICK=1: a wedge that is not a sheet keeps -1 for the straight parts (opaque). Import after the mitsuba variant is set, instead of edge_fix."""
import inspect, textwrap
import sionna.rt.radio_materials.radio_material as _m
s = textwrap.dedent(inspect.getsource(_m.RadioMaterial._diffraction_matrix)); a, b = s.index("# Apply diffraction coefficients"), s.index("# Embed into to_world transformation"); assert s.count("r_te_0, r_tm_0, _, _ =") == 1
s = s[:a] + '''_, _, t_te, t_tm = itu_coefficients_single_layer_slab(dr.abs(dr.dot(ki_local, n0_local)), eta, self._d, wavelength)
    t_te = t_te * reduction; t_tm = t_tm * reduction; thick = exterior_angle < 1.98 * dr.pi
    back = jones_matrix_rotator(ki_local, e_i_s_0_hat, phi_hat_prime)
    i_real = back @ mi.Matrix2f(dr.select(thick, 0, t_te.real) - 1, 0, 0, dr.select(thick, 0, t_tm.real) - 1) @ w_0_in
    i_imag = back @ mi.Matrix2f(dr.select(thick, 0, t_te.imag), 0, 0, dr.select(thick, 0, t_tm.imag)) @ w_0_in
    m_real = dr.select(wide_exterior, r_0_real, r_n_real); m_imag = dr.select(wide_exterior, r_0_imag, r_n_imag); d12 = d1 + d2
    real = i_real*d12.real - i_imag*d12.imag + r_0_real*d4.real - r_0_imag*d4.imag + m_real*d3.real - m_imag*d3.imag
    imag = i_imag*d12.real + i_real*d12.imag + r_0_imag*d4.real + r_0_real*d4.imag + m_imag*d3.real + m_real*d3.imag

    ''' + s[b:]
exec(compile(s, "edge_full", "exec"), _m.__dict__); _m.RadioMaterial._diffraction_matrix = _m.__dict__.pop("_diffraction_matrix")
