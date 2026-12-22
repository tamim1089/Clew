"""Known depths of false echoes for a side: garden wall at g behind the antennas' line, standing distance a, neighbour at n. -> (fixed, moving with a)."""
def depths(g, a, n):
    fix = [g, 2 * g] + ([n, n + g] if n else []); mov = [a, g - a, 2 * g - a] + ([n - a, 2 * n - a, n - 2 * a, n + g - a, 2 * n - g - 2 * a] if n else []); return [q for q in fix if q > .3], [q for q in mov if q > .3]
