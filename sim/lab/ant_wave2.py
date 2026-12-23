"""Two counts on the lines the frozen 20 m reader drew from the street side of four seen houses and the west side of G502 (crane/far_lines_*.json):
longest unbroken line, and places where two lines of one floor lie 0.2 to 0.5 m apart in depth (a double line for one thick wall). SIMULATED data."""
import json, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../docs/debate/agents/crane")
tot = 0
for h, name in (("G501", "G501_front_pole_back10"), ("G502", "G502_front_pole_back10"), ("G504", "G504_front_pole_back10"), ("G505", "G505_front_pole_back10"), ("G502 west", "G502_west_pole_aim")):
    pts = json.load(open(f"{D}/far_lines_{name}.json"))
    lines = []
    for f in sorted({p["floor"] for p in pts}):
        open_ = []
        for p in sorted((p for p in pts if p["floor"] == f), key=lambda p: (p["u"], p["v"])):
            for l in open_:
                if 0 < p["u"] - l[-1]["u"] < 0.15 and abs(p["v"] - l[-1]["v"]) <= 0.1:
                    l.append(p); break
            else:
                l = [p]; open_.append(l); lines.append(l)
    long_ = max((l[-1]["u"] - l[0]["u"] + 0.1 for l in lines), default=0)
    real = [l for l in lines if len(l) >= 5]
    double = []
    for i, a in enumerate(real):
        for b in real[i + 1:]:
            over = min(a[-1]["u"], b[-1]["u"]) - max(a[0]["u"], b[0]["u"])
            gap = abs(sum(p["v"] for p in a) / len(a) - sum(p["v"] for p in b) / len(b))
            if a[0]["floor"] == b[0]["floor"] and over >= 0.4 and 0.2 <= gap <= 0.5:
                double.append((a[0]["floor"], round(gap, 2), round(over + 0.1, 1)))
    tot += len(real)
    print(f"{h}: {len(real)} lines of 0.5 m or more, longest {long_:.1f} m, double-line pairs {len(double)} {double}")
print("lines in all", tot)
