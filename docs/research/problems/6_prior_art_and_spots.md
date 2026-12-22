# Problem 6: prior art for the side-wall method, and how few standing spots (16 Dec 2026)

## Question
A. Which published paper, thesis or patent comes closest to "one transmitter stands outside, the officer walks away on the same side with a receiver, the double bounce (facing wall plus side wall) draws the side wall along its length through the front wall", and what is different?
B. Unknown: the smallest set of standing spots x0 (3 to 5) and where they go. Data: side walls at x = 1 to 14 m, facing walls at 3 to 12 m, walker over -3 to 17 m, slant tan 0.3 to 2.2, both legs through the 15 m front. Condition: still draw the walls found with 21 spots.

## Answer in three sentences
A. The physics and the two-step recipe are old: seismic "prism" or "duplex" waves image a vertical flank with one bounce off a horizontal reflector (Dai and Schuster 2013). A fixed shot with a receiver line IS our geometry, and its published steps (image the flat reflector first, then the double bounce, dip filters) are ours. No through-wall paper or patent I could open does this on one side with separated units; the closest, Sensors 2016, draws corner points and guesses the walls between them. What may be ours is only the use (RF, through a house wall, fixed transmitter plus walker, side walls drawn along their length), and my search was not exhaustive.
B. Geometry alone lights at most 78% of side-wall length from any number of spots, and 3 spots reach 78% once but only 30% twice. 4 spots at x0 = -1, 2, 13, 16 m reach 78% once and 63% twice (geometric upper bound); a stricter count gives 51% once, 21% twice. A rule that needs 4 agreeing spots cannot be met with 4 or 5 spots, because a wall face is lit only from the spots on its own side.

## Papers read
- Dai and Schuster 2013, SEG abstract, 4 pages [full]. Problem: image salt flanks that primaries miss. Method: image the flat reflectors with RTM, then Born-model the source-side reflection from that image and correlate with the receiver wavefield, then repeat receiver side. Result (simulated): 301 shots every 20 m, 601 receivers every 10 m, flank "clearly imaged"; cost twice a normal migration. Assumes known smooth velocity, dense shots. Quote: "A prism wave is defined to be a doubly scattered wave from, typically, a vertical reflector" (p. 3861); "there is no need to pick the horizontal reflectors prior to migration of the prism waves" (summary).
- Jia et al., Sensors 2016, PMC5038719 [full, text via PMC XML; the last two figure paragraphs read, tables none]. Problem: wall layout from one side. Method: 2T8R array at two spots on one side, squint views of plus and minus 25 degrees, back-projection (their eq. 1), incoherent sum (eq. 4), CA-CFAR (eqs. 5 to 7). Result: CST simulation, 3 m by 3 m building, corners imaged, 45 cm cross-range resolution at 7 m. Quote: "the images of all corners can be applied for determining the layout of all building walls". Unknown: no experiment ("experimental validations ... must be accomplished"), walls are inferred between corners, not imaged.
- Setlur, Amin, Ahmad 2011, 38 pages [part: abstract, introduction, section III start, conclusion; sections IV and V skimmed]. Problem: target ghosts from walls. Method: ray model of single bounces off back and side walls, then mapping ghosts back to the true target. Quote: "A priori knowledge of the room layout, i.e., wall locations and material properties, is assumed." Monostatic 81-element array at 1.53 m standoff; metal sphere. Fails for us: the walls are an input, the target is the unknown.

## Transfer table: assumption against our villa
| Assumption in the closest work | Our case |
|---|---|
| Dai: source and receivers both at the surface, dense shots (20 m / 10 m grid) | holds in kind: one standing shot, walker as receiver line; sparse shots are the unknown |
| Dai: flat reflector imaged first, then the vertical one | holds, same two steps as duplex_map.py |
| Dai: acoustic, no entry layer | fails: front wall and 2.1 m door heights, 10.7 to 19 dB per crossing |
| Jia: wall corners are strong (corner reflector) | fails for us: side wall is smooth, corner is one point |
| Jia: two array positions, squint views, both units together | fails: we separate the units; their method gives 1 point per wall |
| Setlur: layout known | fails: layout is our unknown |
| Any: shared phase between the two units | unknown (needs a link, a body breaks it) |

## Question A, ranked by closeness
1. Dai and Schuster 2013 and the duplex-wave work (Malcolm, de Hoop, Ursin; Marmalyevskyy 2005): same bounce, same two-step recipe, another field. This is the origin to credit.
2. Jia 2016: one side, squint views, no side-wall echo, no separated units.
3. Setlur 2011: uses side-wall bounces but as a known aid for targets.
4. CN118393502A [summary, page fetched]: UESTC, building layout sparse imaging for impulse noise. One integrated transceiver moves along the wall; model uses single round-trip delays; no double bounce, no split units. Not ours.
5. US 7973716, US 8207886, US 9185528 (WiFi / multipath mapping), Hillyard 2015 arXiv 1511.06703 (moving transceivers, person localisation): titles and abstracts only [summary]. No sign of fixed transmitter plus moving receiver drawing walls.
Searches: English web and patent terms; Chinese terms (穿墙雷达 单侧 双基地 发射机固定 接收机移动 侧墙 二次反射). Nothing matching came back. This is not a proof of absence: Google Patents and CNIPA full-text search were not usable here. Two items listed in the task (techrxiv 3-D building preprint, "Building layout reconstruction with transmissive and reflective signals") I could not read, so L9 stays open.

## Question B: geometry with numbers (modelled, code in the scratchpad folder below)
Method: for a wall face at x = c with facing wall at depth yw (h = yw + 3 from the walk line), a standing unit at x0 and a walker at x, both on y = -3: tan = |2c - x0 - x| / (2 yw + 6), bounce depth = -3 + k (2 yw + 6) with k = (c - x_near) / (2c - x0 - x). A pair counts if both units are on the face's side of the wall, tan is 0.3 to 2.2, bounce depth is 0.05 to yw, and both legs cross the front wall inside 0 to 15 m at x_unit + tan * 3. 260 wall faces (c = 1..14, both faces, room at least 2 m wide, yw = 3..12), 0.1 m cells, 19 500 cells, spots on a 1 m grid from -3 to 17, walker every 2 cm. Exhaustive search of all subsets.
- All 21 spots, a cell lit if one walker position lands in it ("loose"): once 78.1%, twice 75.7%, four or more 65.3%. Stricter ("tight", at least 5 walker positions = 0.1 m of walk in the cell): once 70.0%, twice 55.4%, four or more 42.3%.
- The rest is lit by no spot. A face of a wall near the house end is lit only by spots on its own side: wall at c = 4, left face, lit by 1.2 spots on average; c = 13, right face, 0.1. Deeper rooms are harder: yw = 3 lights 92%, yw = 12 lights 60%. Tan range matters: 0.5 to 1.5 gives 59% (not 78%), 0.2 to 3.0 gives 81%.
Best sets (once / twice share of side-wall length):
| Spots | Loose: best once | Loose: best twice | Tight: best once | Tight: best twice |
|---|---|---|---|---|
| 3 | 77.6% / 30.2% at -1, 4, 16 | 37.5% / 38.9% at 14, 15, 16 | 47.4% / 20.2% at -1, 7, 16 | 23.1% at 6, 7, 8 |
| 4 | 77.7% / 62.6% at -1, 2, 13, 16 | 74.3% / 77.7% at -1, 0, 15, 16 | 51.3% / 21.5% at 3, 6, 9, 12 | 39.5% at -2, -1, 16, 17 |
| 5 | 77.8% / 62.8% at -3, -1, 2, 13, 16 | 74.6% / 77.7% at -1, 0, 1, 15, 16 | 54.7% / 27.8% at 3, 5, 7, 9, 12 | 40.7% at -2, -1, 15, 16, 17 |
With spots at least 3 m apart: 4 spots -1, 2, 13, 16 give 77.7% once, 62.6% twice (loose); tight 51.3% once at 3, 6, 9, 12 or 50.6% / 30.6% at -1, 5, 10, 16 (5 m apart).
Reading: the end spots (-1 and 16 m, just beyond the house ends) are in every good set because the walker then runs along the whole front toward the wall and both legs stay inside the 15 m front. Middle spots add the walls at c = 6 to 9. Spots next to each other (-1 and 0) give a "twice" that is two near-copies of one view, so their agreement is worth less than two spots 3 m or more apart. Whether a ghost survives such agreement is untested (earlier ghosts at x = 6.8 and 12.8 agree from one spot only).
Check against the sim: 21 spots found 0.559 of the wall (simulated, villa A) against a geometric ceiling of 0.78 (loose) or 0.70 (tight), so the ratio 0.72 to 0.80 is the share that signal and noise let through.

## Rule changes needed
- The rule "evidence added over at least 4 spots" fails at 4 or 5 spots: each wall face is lit only from its own side, so at most 2 to 3 of the 4 or 5 spots can ever see it. Cells seen by 4 or more of all 21 spots are 65% (loose) or 42% (tight); with 4 spots that count is zero.
- Change to: accept a piece if at least 2 spots, at least 3 m apart and on the face's side, agree within 0.3 m in x; accept one spot only above a higher threshold (above the current 4.5 robust standard deviations), and mark it weaker. Tune on villas A and B, score on G1 to G20.
- Add to duplex_map.py `votes`: require both units on the same side of x = c (the `ok` test uses sign(c - m) only; a pair with the walker beyond the wall passes it, though it adds no signal). I did not run this check.

## Test for tonight (on existing data)
Inputs: sim/lab data line_A.npz and the G1 to G20 line files, standing spots -1, 2, 13, 16 only (use the `sites` argument of `load`), new rule above, nothing else changed.
Pass: found at least 0.45 and false share at most 0.15 on villa A, and found at least 0.40 with false at most 0.30 on at least 12 of G1 to G20 (the 21-spot reference is 0.559 and 0). Fail: found under 0.35, or false share over 0.30. Prediction from the geometry: 0.55 times (0.777 / 0.781) = 0.55 for "once"; 0.45 to 0.50 for the agreeing-pair rule.

## Strongest claim for a professor
"We simulate one fixed transmitter and one walking receiver on one side of a house, and map the side walls from the double bounce off the facing wall and the side wall. The double-bounce imaging comes from seismic prism-wave work (Dai and Schuster 2013); we found no through-wall radar paper or patent that does it from one side with separated units, in a limited search. In simulation of 20 simple villas it finds 58% of side-wall length with 11% false (first 15 villas), using 21 spots; with 4 spots at x0 = -1, 2, 13, 16 m the geometry allows at most 78% of the length to be lit."
Do not say: "This is a new imaging method" or "nobody has imaged side walls from one side". Dai and Schuster, Malcolm et al. and Setlur use the same double bounce, and I read only part of the through-wall record. Also do not say 3 spots are enough: they light 78% once but only 30% twice, and the sim has not scored it.

## Sources
- Dai and Schuster 2013, https://doi.org/10.1190/segam2013-0414.1 [full]
- Jia et al. 2016, https://pmc.ncbi.nlm.nih.gov/articles/PMC5038719 [full via PMC XML]
- Setlur, Amin, Ahmad 2011, Villanova PDF [part]
- CN118393502A, Google Patents page [summary: abstract and claim structure]
- Hillyard et al. arXiv 1511.06703; US 7973716, 8207886, 9185528 [summary: titles from search]
- Malcolm and de Hoop duplex-wave work, via search results only [summary]
- Code: /tmp/claude-1000/s/314614984985/scratchpad/papers/6/code/spots.py, run2.py, run3.py, an.py (outputs out2.txt, out3.txt)

## Links I could not open
- https://www.techrxiv.org/doi/pdf/10.36227/techrxiv.24602994.v1 (403, bot challenge): needed to see if its two platforms are on one side.
- https://core.ac.uk/download/4432911.pdf (403, bot challenge): Malcolm duplex waves, needed for the origin credit.
- PMC PDF link (captcha; I used the PMC XML already in the scratchpad instead).
- IEEE 10475432 (A Novel Method for 3-D Building Structure Determination in Through-the-Wall Radar): abstract page only, not opened.
- "Building layout reconstruction with transmissive and reflective signals": search did not return the paper, so I could not read it.
- research.library.mun.ca/12825 (Malcolm 2011): returned a web page, not a PDF.
