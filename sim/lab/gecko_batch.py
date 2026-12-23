"""Gecko round 3: sums and a replay of the live view's data, one line per row. Calculated, no ray trace. Kill lines are in KILL, written before the first run."""
import json, re, math
KILL = {"P11.3.15": "killed if losing one unit removes no wall line", "P11.3.20": "killed if two reads of the screen data give different marks",
        "P11.3.11": "killed if 1 mm of unit sway leaves the face echo's change under a person's echo", "P10.5.7": "killed if noise alone hides an inner wall at 25 mW within 3 inner walls",
        "P10.5.9": "killed if a 1.5 m car cuts no straight line from a 2.3 m antenna to points 0.3 to 2.0 m high in the house"}
def data():
    s = open("app/live.html").read(); return json.loads(re.search(r"/\*DATA\*/(.*?)(?:/\*END|;?</script>)", s, re.S).group(1).strip().rstrip(";"))
D = data()
n = {}
def walk(o):
    if isinstance(o, dict):
        if "by" in o: n[o["by"]] = n.get(o["by"], 0) + 1
        for v in o.values(): walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
walk(D)
print("P11.3.15 marks by unit:", n, "| floors:", [(k, [(w if isinstance(w, str) else None) for w in []]) for k in []])
print("keys:", list(D["floors"][0]), str(D["floors"][0])[:600])
print("P11.3.20 same data on two reads:", data() == D)
lam = .122
for d in (1, 5): r = 2 * math.sin(2 * math.pi * d / 1000 / lam); print(f"P11.3.11 {d} mm sway: face echo changes at {20*math.log10(r):.0f} dB under itself; person sits -62 dB under the face, so {20*math.log10(r)+62:.0f} dB over the person")
g = 2.0
for h in (2.3, 2.8):
    cut = [z for z in (.3, .9, 1.5, 2.0) if h + (z - h) * (22.1 - 6.42) / (22.1 + 3) < 1.5]
    print(f"P10.5.9 antenna {h} m, target 3 m inside: car cuts the straight line for target heights {cut} m")
