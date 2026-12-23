"""Writes docs/debate/morning.html: the night's result from 20 m in plain words. Numbers: README.md table, claude_g503_count.txt, things/furniture_20m_officer.md, ant/journey.md."""
import glob, json, re
n = len(json.load(open("/home/hex/ai-bridge/problems_done.json")))
q = len(re.findall(r"^\*\*\d+\. ", open("docs/debate/DECISIONS_FOR_HEX.md", encoding="utf-8").read(), re.M))
v = {}  # second audit: one verdict per row, sheets 01 to 15
for f in glob.glob("docs/debate/audit/result_[0-9]*.txt"):
    for l in open(f, encoding="utf-8"):
        m = re.match(r"\W*(P\d+\.\d+\.\d+)\W*\|\W*([A-Z]+)", l)
        if m: v[m[1]] = m[2]
good = sum(x == "RIGHT" for x in v.values())
again = f"Then we checked {'all the other 599' if len(v) == 599 else str(len(v)) + ' of the other 599'} the same way, and {good} held. " if v else ""
page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Clew, 6 o'clock</title>
<style>
  body {{ margin: 0; background: #fff; color: #111; font: 20px/1.4 "Times New Roman", "Liberation Serif", serif; }}
  main {{ max-width: 1100px; margin: 0 auto; padding: 16px; }}
  h1 {{ font-size: 26px; font-weight: 600; margin: 0 0 4px; }}
  h2 {{ font-size: 22px; font-weight: 600; margin: 28px 0 4px; }}
  p {{ margin: 0 0 8px; max-width: 38em; }}
  img {{ display: block; width: 100%; margin: 12px 0; }}
  a {{ color: #111; }}
</style>
</head>
<body>
<main>

<h1>From 20 m we see a third of the walls in one house, and mostly mistakes in the next</h1>
<p>Every house here is a pretend house inside a computer. No real radar has been bought or tried.</p>
<picture>
  <source media="(max-width: 700px)" srcset="../pictures/scan_vs_truth_20m_390.png">
  <img src="../pictures/scan_vs_truth_20m.png" alt="Lines the radar drew, next to the real walls of the practice house. Grey was not looked at.">
</picture>

<h2>Walls</h2>
<p>In the practice house we found about a third of the inner walls, and a fifth of what we drew was wrong. The picture counts more strictly, so it says 29 % found and 26 % wrong. We had set our rule on that same house, so expect worse on a new one.</p>
<p>In the second house, from the street, three of every four metres we drew were wrong. The few that lay on a wall were probably luck. Three more houses are waiting. They need a rented computer.</p>

<h2>Upstairs</h2>
<p>From the side, a pole found about 1 in 6 of the upstairs walls. From the street it found none.</p>

<h2>People</h2>
<p>No. From the men's pole, a walking adult was noticed in none of 16 tries. From 6 m up it was 2 of 16. Someone walking past in the street set it off too. The screen says "People: not known", and nobody may read an empty picture as an empty house.</p>

<h2>Furniture and doors</h2>
<p>No furniture, except maybe one very big mirror, and it would look like a piece of wall. We can't tell an open door from a shut one. A sign that found shut doors in the practice house was no better than a coin in the second one.</p>

<h2>The garden</h2>
<p>We don't search the garden. The garden wall throws back echoes that cover parts of the house, and we mark those parts as not looked at.</p>

<h2>The live screen</h2>
<p><a href="../../app/live.html">Open it here.</a> Two dots walk outside the house. Parts that get old turn red. Grey was never looked at. It is a demo with pretend scans.</p>

<h2>What to buy</h2>
<p>Nothing yet. The list is ready: two small radios and cables, about USD 1,645 before the shop's shipping and duties. Order it only after our rule works on a new pretend house. <a href="../hardware.md">The full list.</a></p>
<p>One thing came off the later list: two satellite receivers, about USD 740. The program can use the front of the house as its ruler, so two men with a tape measure are exact enough for the walls. Each man needs one pole with two antennas. He walks past the house low, then back again high, and stops every 10 cm for half a second. The program needs both walks to tell downstairs from upstairs. From the side it then draws more mistakes, about 3 in 10 instead of 2 in 10. All this was tried on one pretend house.</p>

<h2>The problems page</h2>
<p>All 2,330 problems have an answer. {n} have a tick. Tonight we picked 48 ticks at random and checked them again: 29 held, 4 were wrong, and 15 said too much or missed the question. {again}Every one that failed lost its tick. Some we corrected, and those got a tick back only when a new checker said they were right. The rest of the list needs a fix, a test, a real radio, or a word from you.</p>

<h2>Your turn</h2>
<p><a href="DECISIONS_FOR_HEX.md">{q} questions only you can answer.</a> The first one is the rented computer.</p>
<p>Please plug in a USB disk, 16 GB or more. The raw scans are on this laptop and nowhere else.</p>

</main>
</body>
</html>
'''
open("docs/debate/morning.html", "w").write(page); print(n, "settled; written")
