# Crow: another block, permittivity 1.3 times the drawn one in every block wall, same loss setting
for k in ("bnd", "out", "in"): V.EPSF[k] = V.EPSF.get(k, 1.0) * 1.3
