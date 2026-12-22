"""The frozen switch script (with the excess numbers), with Otter's delays in place of Ant's, changed in memory only. Chosen AFTER seeing G503 was possible. Run: ... ant_wall_otterdelay.py <G503|G504>"""
s = open("sim/lab/ant_wall_excess.py").read(); a = "exec(compile(src,"; assert s.count(a) == 1
exec(compile(s.replace(a, "assert src.count(b'G503=.094') == 1 and src.count(b'G504=.069') == 1\nexec(compile(src.replace(b'G503=.094', b'G503=.250').replace(b'G504=.069', b'G504=.057'),"), "sim/lab/ant_wall_excess.py", "exec"), {"__name__": "__main__"})
