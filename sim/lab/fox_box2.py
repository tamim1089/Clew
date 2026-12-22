"""Fox boxes, version 2. SIMULATED. fox_box.py (frozen 767ade86...) plus one filter set on G502 and G503 only:
a box under 0.2 m wide, or one that reaches within 0.1 m of either end of the side, is dropped (that is where the side walls stand).
  fox_box2.py run <villa> <pictures dir made by fox_box.py pict>"""
src = open("sim/lab/fox_box.py").read()
old = "    return out\n\ndef score("
assert src.count(old) == 1
src = src.replace(old, '    return [o for o in out if o["b"] - o["a"] >= 0.2 and o["a"] >= 0.1 and o["b"] <= D - 0.1]\n\ndef score(')
src = src.replace('line("frozen rule", LIMIT)', 'line("version 2", LIMIT)')
exec(compile(src, "sim/lab/fox_box.py", "exec"), {"__name__": "__main__", "__file__": "sim/lab/fox_box.py"})
