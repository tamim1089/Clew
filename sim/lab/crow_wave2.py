"""Crow: how wide is a found rate from this few people? Wilson 95 % interval. Counts from docs/debate/agents/crow/two_sides.md."""
from math import sqrt
for name, k, n in (("standing", 22, 44), ("sitting", 5, 50), ("lying", 3, 50)):
    z = 1.96; p = k / n; c = (p + z * z / (2 * n)) / (1 + z * z / n); h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    print(f"{name}: {k} of {n} = {p:.2f}, 95 % {c - h:.2f} to {c + h:.2f}")
