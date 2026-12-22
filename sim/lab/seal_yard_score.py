"""Seal: score the yard card (docs/debate/agents/seal/yard_card.md). Run: seal_yard_score.py yard_G502_east_full.txt yard_G502_east_curtain.txt
Kill line written before the run: a spot at 1 to 8 m within 35 dB of the outer wall over 1 m of walk or more is a false wall.
Added 22:55, before any result was home: tonight's wall rule draws down to 46 dB, so spots between 35 and 46 are marked "watch". Simulated.
The metres are the card's column "within 3 dB of the peak at that depth", which need not be one unbroken stretch."""
import sys
for f in sys.argv[1:]:
    rows = [l.split("|") for l in open(f).read().split("group | strongest spot of the wall map")[1].split("\n")[1:] if l.count("|") == 4]
    print(f"== {f}")
    for r in rows:
        g, lev, d, y, m = r[0].strip(), *(float(x) for x in r[1:])
        v = "reference" if g in ("all", "house_only") else "FALSE WALL" if lev >= -35 and m >= 1 else "watch" if lev >= -46 and m >= 1 else "not seen"
        print(f"{g:18s} {lev:7.1f} dB at depth {d:5.2f} m, walk {y:5.1f} m, over {m:4.1f} m: {v}")
