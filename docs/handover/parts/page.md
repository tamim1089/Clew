# Handover: the page (app/villa.html and everything in app/)

Written 2026-12-22, 16:12 to 16:16, from docs/agents/2026-12-22/page.md, the files themselves and the session record. Paths start at the repository folder. "Simulated" means Sionna RT traces of made-up villas. Nothing here was measured in a real house.

**Read this first.**
1. Every radar drawing now in the page comes from scans made before 08:13 on 2026-12-22. All scans up to then, and more made later that day, are void because of faults in the simulator (section 4). The page shows how a result would look. It is not a result.
2. The page is blank until three.js is installed again: `cd app && npm ci`. The folder app/node_modules was missing at 16:12.

## 1. Goal and pass mark

The user's words:
- 2026-12-12: "then i can get a web ui where i can see how our readings will look like on the ipad for the building ?"
- 2026-12-12, about the first page: "this is not enough details", "i need the dots map of extrme detail", "this looks like claude geomtric bullshit". About the second: he wanted a view "like you are spraying tiny dots on the surfaces to see it", as an engineering technique and not as a drawing style.
- 2026-12-22, with three pictures: "are we gonna get a similar vision inside the vila lik this ?"
- Same night: "we can have two drones or two guys walking around". And: "i need by the morning a system that has the ability to picture the house from inside like it was captured fully by a 144p camera."
- "i just wanna make sure there is people there, and differeciate that it sa human not a shoe or a cat".
- Goal text the user started the night with (docs/overnight-brief-2026-12-22.md): "app/villa.html should look as close as possible to the furnished cutaway villa in my 3 pictures, using only what the radar really found." "never invent a result or draw something the radar did not find. Mark guesses as guesses."

The three pictures are saved in docs/handover/parts/page_pictures/ (user_picture_1.jpeg, 2.png, 3.jpeg):
1. A cutaway from above at an angle. White walls with a thick black cut edge, sofa, dining table with chairs, bed, kitchen, stairs, windows. All rooms visible at once.
2. The same kind of house straight from above, white furniture with shadows on a pale floor.
3. A cut through the side, two floors above each other, with beds upstairs and a sofa and kitchen below.

They are drawings of a designer's model, made with full knowledge of the house. The user was told the same night that nothing tested came close to them.

Pass mark:
- The page itself has no 99 % number of its own. docs/prompt-99.md sets 99 % for walls, doorways, furniture and people on 40 new villas. The page can only be as good as those rules.
- Test used for the page: can an officer at the door answer three questions from it. Where are the people? Which way do I go in? What is unsure?
- Design rules of the user: warm paper background, near black text, one accent colour, no grey second text colour, no box inside a box, checked by eye at 390 px and 1440 px wide.

## 2. Where it stands

- The page works. Checked at 16:13 on 2026-12-22 in a copy outside the repository, after `npm ci`: G113 draws at both sizes with no error in the browser log.
- As a picture it is a plain cutaway: neutral walls cut at 1.5 m, both floors at once, plain boxes for furniture, people in the accent colour. It is far from the user's pictures, because the radar rules give boxes without names and no windows, stairs or kitchen.
- There is no number that holds today. No rule had passed on scans with all simulator repairs when this was written. The newest wall rule on repaired scans (one villa, G502, simulated) showed 0.13 of the metres at 0.20 wrong and 0.16 at 0.50 wrong and was closed as failed (docs/agents/2026-12-22/walls.md, line of 16:10:16). See the walls file of this handover.

**Do not quote these any more.** They stand in the page, in tools/villa_sources.tsv and in results/figures/app/final/numbers.txt. All are simulated, on void scans, villas G111 to G120, each scored once:

| Part | Old number |
|---|---|
| Ground floor inner walls | 248.8 of 324.5 m shown, 15.0 of 265.8 m drawn wrong |
| Upper floor inner walls | 291.3 of 346.4 m shown, 46.9 of 372.3 m drawn wrong |
| Doorways | 9 of 25 open and 16 of 38 shut found, 25 of 33 marks right |
| Furniture | 40 of 86 pieces found, 44 of 67 boxes right |
| People (G101 to G109, not G111 to G120) | 0.79 of the people found, 0.32 false people per house |

The wall sums were added up again from app/villas/*.json at 16:14 and agree. The others are copied from tools/villa_sources.tsv.

**Old demo data that must not be shown as a result:**
- app/villas/*.json, all 32 villas (G41 to G52, G101 to G120), written 07:31. The label "test villa" in the page (13 villas) means only that the rule was tuned on other villas. It does not mean the scan was right.
- results/figures/app/final/*.png and numbers.txt, 07:32.
- app/data/ and app/index.html: villa A of 2026-12-12. Those walks were traced without edge echoes at all, and with too small a table for paths. Files in app/data named spray_G... are later maps of the night, also before the repairs. The page villa.html reads nothing from app/data.
- app/data/frames/900.json: person and animal placed by hand, walls from a saved plan. Its own status says "page test frame (not a result)".
- app/data/frames/901.json: villa A, not checked by us again.
- All pictures in results/figures/app/ and results/figures/progress/ named app_9xx.

## 3. Trial and error, in order of time

No radar test is listed here, only the page. "Prediction" is given where one was written down. For most page changes none was, which was a gap in our method.

| When | Idea | Result | Verdict and files |
|---|---|---|---|
| 12 Dec, about 05:25 | First iPad page: walls as lines, one person and one animal placed by hand (frame 900) | User: not enough detail, looks like drawn geometry | Closed. results/figures/app/app_900_*.png |
| 12 Dec, about 06:49 | Every reading of villa A as a dot, 148,195 dots: white walls on a 5 by 2 cm grid, red movement, blue corners (frame 901) | User: still not what was asked, he wanted dots on the surfaces | Closed. index_dots_v1.html in results/figures/app |
| 12 Dec, 06:56 to 07:01 | One small round disc per echo, laid on the surface it came from, in rows at the measured heights (frames 902, 903) | Surfaces readable from the street side. No user verdict found in the record. Then parked | In reserve. app/index.html, app_902_*, app_903_* |
| 22 Dec, about 04:00 | New page villa.html: a turnable cutaway with buttons Radar, Real, Both, one villa (G41) | From the street alone 13 of 34 m of inner wall. With the two sides added 25 of 34 m (simulated, void scans, taken from the session record) | Kept as base |
| 22 Dec, 06:02 | Look at G102 at both sizes before changing anything | Faults seen: walls the loudest thing, people not; full height walls hide rooms; second floor behind a menu; on 390 px the house fills under half the free height; floor not seen looks like empty floor | Led to the rewrite. State before: results/oneside/around/v3/villa_before.html and export_villa_before.py |
| 06:09 | Neutral walls cut at 1.5 m with a dark cut face, people in the accent colour with labels, both floors at once, rooms numbered, hatch for floor not seen, way in marked | People are seen first | Held |
| 06:10 | House small on the phone (250 of 390 px), room names hit walls, hatch too loud, walls too brown | House now 330 to 370 of 390 px. In Both, real walls became green ghosts, because white ones could not be seen | Held |
| 06:12 | Pass with the skill unslop-ui | Nothing to cut. Not run again on the final wording | Held |
| 06:12 to 06:42 | A log watcher to see when other rules were ready | It stayed silent because `cut` held back its output in a pipe. I saw the new data about half an hour late | Our mistake. Read the files, not a piped log |
| 06:42 | Boxes over 1.4 m tall and at most 0.65 m wide are drawn dark as "Tall, narrow: thing or person" | In practice 12 of 25 such boxes were a standing person | Held |
| 06:46 | Take in doors and furniture (rule things4) | Sums equal the table of the door and furniture agent: 33 marks, 25 right, 67 boxes, 44 right | Held as a check of the exporter |
| 06:53 | Room numbers landed on walls in full rooms | Number goes to the freest floor, and is left out if there is under 0.3 m free | Held |
| 06:58 | Long labels of people covered each other at 390 px (G102) | "P1" and "P?" on the phone, "Person 1" and "Person?" on the laptop | Held |
| 06:42 to 07:17 | Version 4 walls for G47 to G52 | The lead did not accept version 4, taken out again | Closed |
| until 07:17 | Exports through the shared queue tools/slot.sh | Waited for hours behind scans. Now they run directly | Closed |
| 07:20 | Look at the final pictures | Three text faults: Real view said "walls only" upstairs, G111 had no way in, "0 of 0 open doorways". All fixed | Held |
| 07:27 | Skill taste | It takes a web address apart. No use for this page | Closed |
| 07:28 | People picture with G109 | 41.8 of 86.1 m wrong upstairs with up4/plan4. The older up3 plan had 22.8 of 67.1 m wrong. The lead had thought up3 was the cause | G102 used instead: best over both floors, 0.8 of 47.0 m wrong upstairs |
| 07:30 | New exporter: runs no radar rule, reads one table of sources | 26 villas in 3.8 s. Same walls, people and scores as the old one, apart from 0.1 m rounding and new upstairs plans | Held. Old one: results/oneside/around/page/export_with_v3_rules.py |
| 07:30 | Furniture as bed, sofa, table, chair, wardrobe, shelf, fridge when a rule is sure of the name | No rule sets a sure name, so shapes appear only in the Real view | In place, unused in Radar |
| 07:30 | Faint 0.6 m floor tiles | Marked as assumed in the text | Held |
| 07:31 | Long numbers folded under "Numbers and assumptions" on the phone | The house gets the space. "Simulated" and the line about shut doors stay visible | Held |
| 07:32 | G108 to G110, G51, G52 said "0 doorways found", but no doorway rule had run there | Now left out. "Nobody looked" and "looked, found none" are different | Our mistake, fixed |
| 07:31 | Hide double lines upstairs (0.15 to 0.35 m apart, G113, G117, G118) in the page? | Refused. Merging belongs in the rule, or the page would hide a fault | Open for the upper floor rule |
| 08:13 to 11:40 | Simulator faults found one after another by the lead and the other agents | All drawings in the page became void. The page was not changed after that | See section 4 |

Other data mistakes on the way: the first exporter failed on people entries with three values (G42), and failed on G47 and G48 with version 4 walls. I once wrote wrong wall sums into the sources table (245.6 and 14.8) and corrected them from the JSON files (265.8 and 15.0).

## 4. Traps

- **Void scans.** A scan counts only if its npz file has all of these: `edge_mix` = 2 and `s_fix`, `joints`, `rim_pairs`, `edge_tones`, `hollow_rims`, `short_bounces` = 1. That means scans started after about 11:40 on 2026-12-22. The check is sim/lab/scan_check.py. The exporter does **not** check this. Before a new source line goes in, somebody must.
- **Missing three.js.** app/node_modules is not in git and was gone at 16:12. Sign: the page has buttons but no list of villas and no house. Repair: `cd app && npm ci` (version 0.187.0).
- **Missing .venv.** The user's disk clean-up empties it. Rebuild line: tools/requirements.txt. git does not hold app/data either.
- **file:// does not work.** The page loads modules and JSON, so it needs a small web server.
- **"Way in" and outer walls come from the villa's plan**, not from the radar. The page says "seen by eye, from the street". With a real house somebody must type them in.
- **Room numbers** are worked out from found and guessed walls. A missed wall joins two rooms, so "Person in room 1" can be a different real room.
- **"Floor not seen"** upstairs is the whole floor, because no such file exists there.
- **Default height.** A box without a height is drawn 0.7 m high (upstairs all of them). The text does not say so. Should be said, or drawn differently.
- **New wall files from .npz** hold single marks, not walls. The exporter joins marks up to 0.35 m apart (`tidy.runs`).
- **make_final.sh empties results/figures/app/final/** before it writes. Copy the folder first if you need the old one. It is also fixed to villas G101 to G120.
- **Scoring in the exporter.** A doorway mark is right within 0.35 m of the wall line and 0.5 m of the middle. A box is right when its middle is within 0.4 m of a real piece: size and name are not judged. This is much softer than the 99 % definition.
- Python modules read the environment variable VILLA when they load. So export_villa.py starts itself once per villa. Do not loop inside one process.
- **G401 to G440** are the closed final test. Do not export or look at them.

## 5. Unfinished

Nothing of the page was running or waiting, on Colab or on the laptop, so nothing was stopped. The page never used Colab.

### Run it
```
cd app && npm ci && python3 -m http.server 8765 --bind 127.0.0.1
```
Then open `http://127.0.0.1:8765/villa.html?villa=G113&view=radar` (view: radar, real or both). The older dots page is `index.html?frame=903&floor=0`. Stop the server with Ctrl C.

### Check it at 390 and 1440 px
From the repository folder (needs the Playwright headless Chromium in ~/.cache/ms-playwright):
```
mkdir -p /tmp/shots && tools/shot_villa.sh /tmp/shots "G113 G102" radar real both
```
It writes `<villa>_<view>_1440.png` (1440 x 900) and `<villa>_<view>_390.png` (390 x 844) and stops its own server. It prints lines from the browser log; none besides "written" means no error. Then look at every picture. Start on the phone with G102, the fullest one: do labels cover each other, is the way in visible, is a person the first thing seen?

### Put in a new result
1. Save the files of the rule in one folder under results/oneside/around, one per villa.
2. Add one line to tools/villa_sources.tsv **above** the older line of that part. Five columns, separated by tabs: part, file, rule, villas it was tested on, test result. For each villa the first line whose file exists wins.
3. `.venv/bin/python tools/export_villa.py selftest`, then `EXTRA="G501 G502" tools/export_all.sh`. Without EXTRA only the villas in page/first are written.
4. Take the void lines out of the table and the old JSON files out of app/villas, so old and new cannot stand side by side. I left them because nothing may be deleted now.

The exporter was tried on G501 with stand-in walls at 16:13, in a folder outside the repository. It ran, and the Real view of the ground floor drew correctly at 1440 px. The upper floor and the Radar view of a G5xx villa were not tried.

### Input formats (folder results/oneside/around)
House frame in metres: x along the street, y into the house from the front wall, z up. Axis "x" means a wall that runs along x at a fixed y.

| Part | File now used | Format |
|---|---|---|
| walls | page/first/{v}.json | `{"walls": {"x": [[at, from, to], ...], "y": [...]}}` |
| upper | up4/test/{v}.npz, up4/plan4/{v}.npz, page/first/{v}_up.json | npz: arrays `x` and `y`, one mark per row, [place along the wall, at]. JSON as above |
| doors | things4/v2, v1, page; page/first | `"doorways": [[axis, at, from, to, "open" or "shut"]]`, or things4 with `"doorway_detail": [{"gap": [axis, at, from, to], "kind": "open"}]`. `null` means nobody looked |
| furniture | same things4 files | `"boxes": [[x0, x1, y0, y1, height]]` or `"box_detail": [{"box": [x0, x1, y0, y1], "height": h, "person_size": bool, "name": "bed", "name_sure": true}]` |
| upper_furniture | up4/blocks/{v}.json | `"boxes": [[x0, x1, y0, y1]]` |
| people | people/v3/{v}.people, people/v3/b8/h_{n}.d | one JSON per line. Used: the line with the lowest `draw`; `found` [[x, y, ...]], `kind` ("person" or other), `grade` ("sure" or "possible"), and for the score `people`, `cat` |
| floor_seen | page/first/{v}.json | `"unseen": [[x0, x1, y0, y1], ...]` |

### Output format, app/villas/{v}.json
- Top: `status`, `villa`, `set` ("test" or "practice"), `rules` (name, tested, result per part), `width`, `depth`, `floors` (ground first, then upper if there is one).
- Each floor: `found` and `filled` {x, y: [[at, from, to]]} (filled = guessed gap up to 2 m between two found pieces), `shell` (outer walls with openings, each piece [from, to, z0, z1]), `doors`, `boxes` [x0, x1, y0, y1, height or null, name, "upright" or null], `people` [x, y, grade], `bodies` [x, y] (moves, height unclear), `unseen`.
- Scores: `wall_score` [metres found, real metres, metres drawn, metres drawn wrong], `door_score`, `thing_score`, `people_score`.
- `truth`: the real villa (walls, things, stairs, people or still, cat). Only for the Real and Both views.
- app/villas/list.json: order of the villas in the menu, from tools/villa_list.py.

### How the page is built
One file, no build step, three.js 0.187.0. One 3D scene per floor, one camera for all, drawn into separate parts of one canvas. Upper floor above on the phone, to the right on the laptop. It draws only after a change. Main functions: `rooms()` numbers the rooms, `ways()` finds the openings in the front wall, `shape()` draws named furniture, `floorScene()` builds a floor, `build()` writes the texts, `fit()` places the camera. Constants at the top: CUT = 1.5 m wall height, LOW = 0.35 m for the outer walls nearest the viewer, C = colours.

What is drawn how: found wall solid; guessed wall thin with a dashed outline; shut door brown; floor not seen hatched; sure person in full accent colour, possible person pale with "Person?"; tall narrow box dark.

### Missing, and from whom
- Any wall, door, furniture or people file from repaired scans.
- Upstairs plans in which double lines are merged.
- People files for G111 to G120 or the new villas. The page says "No search for people in this villa yet", which is true. The exporter took a stand-in file of G102; that was not drawn in the page. People upstairs are not supported.
- `name_sure` marks on furniture, given only after a test on new villas.
- Low scans upstairs (scan kind "upfoot") for furniture there.

### Never checked
A real phone or iPad, touch, turning the view by hand, the opened fold on a phone, a reader who has never seen the page, an officer.

## 6. Not tried yet, best first

1. **Mark or empty the page until valid data exists.** Reason: it now looks more certain than it is. Cheapest test: a line in the page "old demo, simulator faults" driven by a field in the JSON, and show it to the user. A few lines in export_villa.py and villa.html.
2. **Let the exporter refuse void scans.** Each result file would carry the marks of its scans, and the exporter stops without them. Cheapest test: one old and one new file.
3. **Show how sure each wall is.** Rules give a score per line. Draw weak lines paler or shorter. Guess: helps the officer more than nicer furniture. Test: same villa with and without, ask one person which walls they would trust.
4. **Ask the three door questions of one person who has not seen the page**, on a phone, with a clock. Nobody has done this. Costs five minutes.
5. **A view straight from above**, like the user's picture 2. Guess: rooms and boxes read better and labels cover less on 390 px. Test: change `el` in `fit()` to about 1.5 and compare pictures of G102.
6. **The surface dots of index.html inside the cutaway.** The user asked for sprayed surfaces on 12 December. Real echoes on found walls would show the evidence without inventing anything. Test: one villa with a repaired scan. Guess, untested.
7. **A side cut through both floors**, like picture 3. Only useful when floor heights and upstairs furniture are found.
8. **Names for new furniture kinds** (kitchen, cabinet, tv unit, washer) in `shape()`. They are plain boxes even in the Real view now. Only worth it for the comparison view until a rule can name things.

## 7. Files

| File | What |
|---|---|
| app/villa.html | the page, last change 07:31 |
| app/villas/*.json, list.json | its data, void as results |
| app/index.html, app/data/ | older dots page for villa A (12 December), 120 MB of data, not in git. Its live data writer is sim/live.py, its pictures tools/shoot_app.py |
| app/package.json, package-lock.json | three.js version |
| tools/villa_sources.tsv | which rule feeds which part |
| tools/export_villa.py, export_all.sh, villa_list.py | write app/villas |
| tools/shot_villa.sh | pictures at 1440 and 390 px |
| results/figures/app/make_final.sh | remakes the ten final pictures, empties final/ first. Only its syntax was checked in this place; the same script ran from another folder at 07:31 |
| results/figures/app/final/ | ten pictures and numbers.txt, void as results |
| results/oneside/around/page/ | first/: inputs saved from the old rules. The exporter needs them |
| results/oneside/around/v3/villa_before.html, export_villa_before.py | state before the rewrite |
| docs/agents/2026-12-22/page.md | log of the work |
| docs/handover/parts/page_pictures/ | the user's three pictures |

No radar rule was frozen for the page, so there was no checksum file. Checksums (sha256, first 16 characters) at 16:14:
```
f17a3ea7ac760ce8  app/villa.html
a6e7049076173c93  app/index.html
2f4895f9273b00f8  tools/villa_sources.tsv
a0af87d7a270afc0  tools/export_villa.py
8d662954c2026e2a  tools/villa_list.py
ad8562e1873366a2  tools/export_all.sh
92754738f4e1e729  tools/shot_villa.sh
e7d69dd196686dd6  results/figures/app/make_final.sh
```
