"""PRACTICE, not a score: fox_box.py (frozen, unchanged) re-scored on G503 with the wall marks of claude_wall_rule.py. SIMULATED.
  fox_box_marks.py <villa> <pictures dir>"""
import sys
src = open("sim/lab/fox_box.py").read()
new = '''def wall_marks():
    import claude_own_level as O, claude_wall_rule as R
    u, v, Aw, Ae = O.maps(villa); lim, M = R.draw(u, v, Aw, Ae)
    print(f"wall marks of claude_wall_rule: {len(M)}, limit {lim:.1f} dB")
    return np.array([u[k] for k, _ in M]), np.array([x for _, x in M])

'''
a, b = src.index("def wall_marks():"), src.index("def boxes(")
src = src[:a] + new + src[b:]
sys.argv = ["fox_box.py", "run", sys.argv[1], sys.argv[2]]; sys.path[:0] = ["sim", "sim/lab"]
src = src.replace('line("frozen rule", LIMIT)', 'line("PRACTICE new wall marks", LIMIT)') + 'line("PRACTICE no wall marks", LIMIT, True, False)\n'
exec(compile(src, "sim/lab/fox_box.py", "exec"), {"__name__": "__main__", "__file__": "sim/lab/fox_box.py"})
