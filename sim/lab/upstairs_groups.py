"""Hawk (upstairs): every problems-page row marked "test" goes into exactly one experiment (or one of two bins).
Reads /home/hex/ai-bridge/problems_answers.json and docs/debate/PROBLEMS.md, writes agents/upstairs/test_groups.json and .md.
A row goes to its section's group unless it is named in MOVE. Rows added later are placed by section; the script stops on a
new section. Minutes are estimates (one far side is 4 min of card at 8 million rays: 238 s measured on G502 west).
  .venv/bin/python sim/lab/upstairs_groups.py"""
import collections
import glob
import json
import os
import re
import shutil
import sys
import time

ANSWERS = "/home/hex/ai-bridge/problems_answers.json"
OUT = "docs/debate/agents/upstairs/test_groups"

# code: (title, owner, card min, laptop min, what is done, tick when, rule out when)
G = {
 "SCORER": ("Controls and scoring battery", "Crow", 0, 60,
   "Run one set of controls that must fail on the stored results: another house's walls, empty house, shuffled tones and places, average plan, swapped door states and furniture, a second scorer, per-house ranges.",
   "the real score beats every control and carries its range", "a control scores as well, so the claim is dropped"),
 "SENSORPLAN": ("Where and how to stand, replayed on traced echoes", "Owl", 0, 60,
   "Replay the traced people and wall echoes from 20 m under each way of scanning: places, walk, height, stop time, one or two units, drone, next-place chooser, adding with phase.",
   "it beats the even route on found people or walls at equal minutes on a house not used to choose it", "the gain is within the spread between two seeds"),
 "PAGE": ("Officer screen rebuilt from far results", "Heron", 0, 90,
   "Rebuild the screen from the far results, replay one mission along the walk, and check it by screenshot at 390, 1024 and 1440 px (contrast, print, tap, lost link, old marks).",
   "the screenshot or replay meets the row's pass line", "the element cannot be backed by a result and comes off the screen"),
 "READING": ("One reading session with people", "Heron prepares, hex runs", 0, 60,
   "Three to five people (hex or an officer) read the screen on a phone for 30 minutes and answer one fixed sheet.",
   "every reader answers right", "one wrong reading, so that mark or word is changed"),
 "WALLRULES": ("Wall-drawing rules on stored far files", "Crane", 0, 60,
   "Score each change to how walls are drawn (run length, summing over places, weighting sides, snapping, end filling, limit set on half the walk) on the far files at home, each frozen first.",
   "0.05 more of the walls shown at no more wrong, on two houses", "no gain, or the wrong share rises"),
 "OUTREMOVE": ("Removing the outside from stored far files", "Raven", 0, 60,
   "Run every removal method on the far files (two heights, end-of-walk template, low rank, bright points, seismic multiple removal, rear antenna, sharpness and mirror pairs) and count true and false wall metres.",
   "false metres halve at the same true metres on two houses", "under 1 dB less copy, or true metres go as fast as false ones"),
 "OUTSWITCH": ("Outside switched off one part at a time", "Raven", 40, 20,
   "Trace the G502 west pole once per change: neighbour out, garden wall moved 1 m or raised to 4 m, side walls out, ground absorbing, wet or bumpy, house out, row higher or farther back, 4 MHz steps.",
   "a false line moves or drops as that part predicts, so its cause is named", "the line changes under 3 dB: that part is not the cause"),
 "OUTJUNK": ("A yard full of objects, each at its own spot", "Otter", 16, 25,
   "Trace G502 front and west from the 2.3 and 2.8 m poles with one of each street and facade object at its own place along the walk, plus a bare twin, and read each copy at its spot.",
   "its copy stays under -34 dB at every inner depth, so it cannot draw a wall", "under -46 dB everywhere: no concern at all"),
 "FURNITURE": ("Furniture sheet", "Beaver", 16, 45,
   "Trace G502 west and front with and without one of each furniture and fitting kind at known spots, and read each piece's level and box.",
   "the piece stands above the clutter and is boxed within 0.4 m", "under the clutter on every pole and drone row"),
 "DOORS": ("Door sheet", "Mole", 24, 30,
   "Trace G502 three times with its doorways set to different states and kinds (0, 45, 90 degrees, hand gap, sliding, pocket, double, steel, glass, corner, side by side) and score each door once.",
   "open or shut is told right for more than 73 % of doors, which is what guessing shut scores", "open minus shut is under 3 dB at the doorway"),
 "FEATURES": ("Houses with one building feature each spot", "Mole", 32, 40,
   "Trace four G502 copies holding stair kinds, lift, shaft, balcony, porch, garage with car, courtyard, roof room, open plan, niche, beam, column, gypsum wall, pipes and sockets at separate spots.",
   "the feature is drawn where it is or shown as not seen, and walls near it score within 0.05", "nothing changes by 3 dB at its spot"),
 "MATERIALS": ("Materials and water swapped", "Fox", 28, 20,
   "Trace the G502 west side with inner walls of gypsum, concrete, glass, 20 cm block and tile, then damp walls, wet ground and a water film.",
   "the frozen rule still passes (0.50 shown, 0.30 wrong) or the drop is known per material", "under 1 dB change"),
 "VILLAS": ("Four unseen houses from every free side", "Crane (Claude runs the card)", 112, 30,
   "Trace G501, G503, G504 and G505 from each free side at pole and drone heights with their yards, run the frozen rules once, then one house again with a second ray seed.",
   "the number holds across four houses, with its range", "the effect seen on G502 is gone on the others"),
 "PEOPLE": ("One people trace at 32 million rays", "Bat", 64, 30,
   "Trace one set of bodies (standing, sitting, lying, floor, bed, kneeling, curled, against walls, upstairs, stairs, balcony, child, large, pairs 0.3 to 2 m) on two houses and run the frozen detector.",
   "a found share per pose and place with its range", "the summed echo stays under the detection line from every place"),
 "MOVERS": ("Moving things added to the people files", "Wolf", 0, 60,
   "Add fan, curtain, lamp, washer, car, walker, tree, cat, dog, toy, turning chair and a walking person as moving points to the PEOPLE files and count false and found marks.",
   "the thing is not called a person while sitting people are still found", "its echo stays under the detection line"),
 "SHAKE": ("Errors and faults injected into stored scans", "Bat", 0, 45,
   "Add pole sway, tilt, drift, position error, phase noise, jitter, gain steps and cable phase to the stored scans and rescore walls and people.",
   "the error size the score survives is written down", "no change at twice the expected size"),
 "BAND": ("Parts of the band and other antennas", "Lynx", 0, 30,
   "Rescore the stored scans with only parts of the 401 tones, other tone orders, and other antenna patterns and tapers.",
   "a subset shows more walls or finds more people at equal wrong", "equal or worse"),
 "RADIO": ("One calculated radio and kit sheet at 22 m", "Lynx", 0, 40,
   "Work out noise, interference, other senders, two units colliding, exposure, smoke loss and the parts budget on one sheet.",
   "the margin is positive, or a clear fail with its number", "10 dB or more under the noise, or not part of the mission"),
 "SOLVER": ("Rays against full wave on simple shapes", "Ant", 90, 30,
   "Run plate, corner, sphere, cylinder, two-face slab, hollow block, hollow wall, wire, bars, mattress grid, window reveal and one room through both the ray tracer and the full-wave solver.",
   "the two agree within 3 dB, so that part of our scans can be trusted", "full wave puts the effect under -45 dB: leave it out"),
 "CHANGE": ("One change at a time: is it in the data", "Fox", 24, 20,
   "Trace G502 with one wall gone, one wall moved 10 cm, a bare room, two rooms and a door, and antennas inside, and subtract the raw data.",
   "the change stands above the difference between two seeds", "it does not, so that information is not there"),
 "PLANMATCH": ("True plan against 200 rivals", "Bee", 0, 45,
   "Rank the true plan against edited rivals on far echoes of unseen practice houses (known-plan track, marked as such; uses the VILLAS files).",
   "the true plan is in the top 5", "it is not in the top 20"),
 "PRIORS": ("House habits scored as guesses", "Gecko", 0, 45,
   "Apply each habit (room grammar, walls lining up across floors, every room has a door, gap filling) to the stored wall maps and mark every guessed wall.",
   "it adds true metres without raising the wrong share", "it adds false walls, or the habit fails on the plans"),
 "DESK": ("Count on published plans and photos", "Bee", 0, 60,
   "Count the listed features on 30 published UAE villa plans and 30 street or satellite views, and read the two papers and price pages named.",
   "the share is found and written with its source", "the habit holds in under half of the plans"),
 "LEARN": ("Learned rules on 20 new houses", "Hawk", 160, 60,
   "Trace 20 new practice houses from two sides, train the learned wall and furniture rules, and test on houses left out.",
   "it beats the frozen fixed rule on houses left out", "no better than the fixed rule"),
 "SPEED": ("Speed tricks timed", "Seal", 12, 30,
   "Time fewer rays, every second place, dropping weak paths, reusing paths and batching houses on one stored window.",
   "the same score within 0.02 in half the time", "the score moves more than two seeds differ"),
 "AUDIT": ("One pass over the repo and the way of working", "Gecko", 0, 40,
   "One script and checklist: units in tables, table of every try, GPU queue rules, notes between the two AIs, dead-idea list, steps written down.",
   "the check passes by script or by a line in the log", "the item is not needed and the row is struck"),
 "SENSES": ("One table for the other sensors", "Crow", 0, 40,
   "Give every other sensor idea one row: what it answers, its noise and clutter at 22 m, weight, smallest test and the number that kills it.",
   "it answers one hidden thing with a positive margin", "it has no target, or sits under the noise at 22 m"),
 "REAL": ("Only a real wall can tell", "hex with borrowed kit", 0, 0,
   "Needs a real device at a real house: recording router and other signals from the street, thermal camera, window laser, magnetometer, position sensors, antenna calibration.",
   "measured", "measured and nothing there"),
 "HEX": ("Only hex can tell", "hex", 0, 0,
   "A decision, a purchase, a permit, a drill with officers, or opening the sealed houses.",
   "hex decides yes", "hex decides no"),
}

SECTION = dict(zip(
    "1.1 1.2 1.3 1.4 1.5 1.6 1.7 1.8 1.9 1.10".split(), "SOLVER FEATURES FURNITURE OUTSWITCH VILLAS WALLRULES CHANGE VILLAS OUTSWITCH VILLAS".split()))
for keys, vals in (
    ("2.1 2.2 2.3 2.4 2.5 2.6 2.7 2.8 2.9 2.10", "OUTJUNK OUTJUNK OUTJUNK OUTSWITCH OUTREMOVE VILLAS OUTREMOVE OUTREMOVE OUTREMOVE OUTSWITCH"),
    ("3.1 3.2 3.3 3.4 3.5 3.6 3.7 3.8 3.9 3.10", "SENSORPLAN SENSORPLAN SHAKE SHAKE BAND BAND SENSORPLAN SHAKE SENSORPLAN SENSORPLAN"),
    ("4.1 4.2 4.3 4.4 4.5 4.6 4.7 4.8 4.9 4.10 4.11", "MATERIALS WALLRULES WALLRULES WALLRULES WALLRULES FEATURES VILLAS PRIORS LEARN SCORER VILLAS"),
    ("5.1 5.2 5.3 5.4 5.5 5.6 5.7 5.8 5.9 5.10 5.11", "DOORS DOORS DOORS DOORS DESK FEATURES FURNITURE FURNITURE FURNITURE FURNITURE SCORER"),
    ("6.1 6.2 6.3 6.4 6.5 6.6 6.7 6.8 6.9 6.10 6.11 6.12", "PEOPLE PEOPLE PEOPLE PEOPLE SENSORPLAN MOVERS MOVERS MOVERS MOVERS PEOPLE SENSORPLAN PEOPLE"),
    ("7.1 7.2 7.3 7.4 7.5 7.6 7.7 7.8 7.9 7.10", "DESK DESK DESK DESK PLANMATCH PLANMATCH PRIORS PRIORS PRIORS PLANMATCH"),
    ("8.1 8.2 8.3 8.4 8.6 8.7 8.8 8.9 8.10", "SOLVER SOLVER SOLVER MATERIALS FEATURES MOVERS SOLVER SPEED SOLVER"),
    ("9.1 9.2 9.3 9.4 9.5 9.6 9.8 9.9 9.10", "REAL REAL REAL REAL REAL SENSORPLAN SENSES SENSES SENSORPLAN"),
    ("10.1 10.2 10.3 10.4 10.5 10.6 10.7 10.8 10.9 10.10", "SCORER SCORER SCORER SCORER DESK AUDIT AUDIT AUDIT AUDIT AUDIT"),
    ("11.1 11.2 11.3 11.4 11.5 11.6 11.7 11.8 11.9 11.10", "PAGE PEOPLE PAGE PAGE READING READING PAGE RADIO RADIO DESK"),
):
    SECTION.update(zip(keys.split(), vals.split()))

MOVE = {
 "SOLVER": "1.2.14 1.3.20 1.10.5 2.2.13 2.3.7 2.4.12 2.10.12 3.6.15 5.3.18 5.4.19 5.9.2 5.9.12 5.10.2 5.10.6 5.10.7 6.8.18 "
  "8.10.13 10.4.17 ",
 "CHANGE": "1.1.13 2.4.16 ",
 "OUTJUNK": "1.2.20 1.4.9 1.4.11 2.4.10 2.4.11 3.1.16 4.6.10 4.7.17 7.2.13 8.7.17 10.5.9 ",
 "OUTSWITCH": "1.9.5 1.9.20 2.1.1 2.1.2 2.1.4 2.1.7 2.1.8 2.1.10 2.2.1 2.4.3 2.4.8 2.7.1 2.8.15 2.9.17 2.9.18 4.5.19 10.1.20 "
  "11.8.6 ",
 "VILLAS": "1.9.18 2.6.9 2.10.15 2.10.20 4.5.2 4.5.3 4.5.4 4.5.5 4.5.15 4.5.18 4.10.11 8.6.2 10.4.4 10.6.16 ",
 "WALLRULES": "1.5.2 1.9.12 1.10.14 3.5.20 4.1.15 4.7.9 4.8.2 4.8.14 4.8.15 9.10.8 9.10.24 11.10.10 ",
 "FEATURES": "1.5.9 1.5.11 2.4.7 4.1.8 4.1.9 4.1.11 4.1.12 4.1.16 4.3.12 4.7.6 4.7.10 4.7.11 4.8.3 4.8.19 5.4.9 7.1.2 7.1.4 7.1.9 "
  "7.2.10 7.2.15 7.2.17 8.3.8 8.3.9 8.3.12 ",
 "DOORS": "1.5.7 1.5.8 2.3.13 4.1.10 4.2.14 4.3.3 4.3.4 4.4.19 8.7.16 10.1.4 10.1.5 11.4.9 ",
 "MATERIALS": "1.5.5 1.5.6 1.7.19 2.2.19 2.5.15 2.9.16 4.4.4 4.6.11 4.8.9 4.9.15 4.10.14 6.5.6 6.5.7 6.10.13 7.8.6 8.6.4 8.7.2 8.7.6 "
  "8.7.18 10.1.18 10.3.19 11.3.16 ",
 "FURNITURE": "1.5.12 1.5.13 1.5.14 1.5.15 1.8.10 1.10.6 4.3.5 4.3.18 4.3.19 4.3.20 4.6.2 4.6.3 4.6.12 4.6.13 4.6.19 4.7.7 5.4.7 "
  "8.3.13 8.6.13 10.1.17 11.4.12 ",
 "PEOPLE": "1.5.16 1.5.17 2.9.4 5.2.8 5.6.13 6.5.3 6.5.4 6.5.5 6.9.17 6.11.1 7.2.16 9.8.4 10.1.8 10.2.18 11.1.8 11.6.2 11.6.6 "
  "11.6.18 ",
 "MOVERS": "2.1.20 2.2.18 4.11.7 5.2.9 5.5.1 5.5.2 5.10.17 5.10.18 6.4.17 6.5.18 6.10.10 6.11.6 6.11.13 6.11.14 6.11.15 6.12.8 "
  "6.12.9 6.12.17 6.12.18 8.1.19 9.8.17 9.10.7 9.10.20 10.1.9 10.1.10 10.3.13 10.3.14 10.3.15 11.1.7 11.2.2 11.4.16 ",
 "SENSORPLAN": "1.9.16 1.9.17 1.10.8 2.4.17 3.3.5 3.3.12 3.3.16 3.4.13 6.1.11 11.3.7 ",
 "BAND": "1.7.10 1.10.7 1.10.12 2.4.19 2.6.14 2.9.6 6.5.13 6.5.15 10.5.5 ",
 "SHAKE": "3.2.16 3.2.17 3.2.18 3.6.8 4.9.13 6.1.20 6.5.19 7.8.8 8.3.17 8.7.1 8.7.13 9.8.16 10.1.19 11.3.11 11.9.7 ",
 "RADIO": "1.9.7 3.5.10 3.5.17 3.6.12 3.7.9 3.7.10 3.7.11 3.7.13 3.7.14 3.8.11 3.8.14 3.8.15 6.5.16 6.9.12 6.11.4 8.7.5 8.7.9 "
  "9.1.20 10.6.17 ",
 "OUTREMOVE": "1.4.19 1.6.10 2.4.14 2.10.14 2.10.16 4.11.2 9.8.9 10.5.14 ",
 "SCORER": "2.10.18 10.6.8 11.4.6 11.4.7 11.4.14 11.6.13 ",
 "PLANMATCH": "1.7.4 1.7.15 4.8.11 4.8.12 7.7.8 7.7.17 7.8.14 7.9.15 9.10.15 10.3.2 ",
 "LEARN": "1.7.16 4.8.13 5.10.8 7.7.3 7.7.4 7.7.5 ",
 "PRIORS": "4.11.5 4.11.6 4.11.16 5.10.9 5.10.10 5.10.11 7.1.3 7.1.12 7.1.14 9.10.11 9.10.30 ",
 "PAGE": "4.8.17 8.7.15 11.5.19 11.5.20 11.6.9 11.6.15 ",
 "READING": "3.10.9 4.11.10 4.11.17 7.9.7 7.9.8 11.1.1 11.3.9 11.3.10 11.4.8 11.4.19 11.4.20 11.7.15 11.7.16 11.7.18 11.7.19 "
  "11.7.20 ",
 "HEX": "3.7.5 4.9.20 5.11.20 10.7.2 11.1.5 11.3.1 11.3.18 11.9.1 ",
 "REAL": "3.4.1 3.4.2 3.4.3 3.4.7 3.4.8 3.4.14 3.4.15 3.4.16 3.6.20 3.8.8 6.8.5 ",
 "DESK": "5.10.13 5.10.14 9.2.9 10.6.3 11.9.18 ",
 "AUDIT": "8.2.17 10.4.12 10.4.20 ",
 "SENSES": "9.10.4 9.10.10 9.10.16 9.10.26 ",
 "SPEED": "10.7.13 ",
}


def main():
    key = lambda k: [int(x) for x in k[1:].split(".")]
    answers = json.load(open(ANSWERS))
    rows = sorted((k for k, v in answers.items() if v.get("s") == "test"), key=key)
    moved = collections.Counter(("P" + r) for ids in MOVE.values() for r in ids.split())
    assert not [r for r, n in moved.items() if n > 1], f"named twice: {[r for r, n in moved.items() if n > 1]}"
    where = {"P" + r: code for code, ids in MOVE.items() for r in ids.split()}
    groups = collections.defaultdict(list)
    for r in rows:
        groups[where.get(r) or SECTION[r[1:].rsplit(".", 1)[0]]].append(r)
    flat = [r for ids in groups.values() for r in ids]
    assert sorted(flat, key=key) == rows and len(flat) == len(set(flat)), "a row is missing or in two groups"
    assert set(groups) <= set(G), set(groups) - set(G)
    stale = sorted((r for r in where if r not in set(rows)), key=key)
    experiments = [c for c in groups if c not in ("REAL", "HEX")]
    assert len(experiments) <= 30
    rate = lambda c: len(groups[c]) / (G[c][2] + G[c][3])
    order = sorted(experiments, key=rate, reverse=True)
    json.dump({c: groups[c] for c in order + ["REAL", "HEX"]}, open(OUT + ".json", "w"), indent=1)

    now = time.strftime("%H:%M")
    unlocks = {"PEOPLE": ["MOVERS"]}
    gain = lambda c: (len(groups[c]) + sum(len(groups[d]) for d in unlocks.get(c, []))) / G[c][2]
    card_order = sorted((c for c in order if G[c][2]), key=gain, reverse=True)
    sizes = [os.path.getsize(f) for f in glob.glob("results/neon/raw_hollow_*far20*.npz")]
    mean_mb, n_files = sum(sizes) / len(sizes) / 1e6, sum(G[c][2] for c in order) / 4
    disk = (f"Disk: {shutil.disk_usage('.').free / 1e6:.0f} MB free here and a far scan file is {mean_mb:.1f} MB ({len(sizes)} measured), "
            f"so the whole card list ({n_files:.0f} files, {n_files * mean_mb / 1000:.1f} GB) cannot be kept above the 1.2 GB floor without freeing space.")
    lines = [f"# The {len(rows)} rows marked \"test\", grouped into {len(experiments)} experiments", "",
             f"Hawk, 2026-12-22 {now}. Rows per minute is rows over card minutes plus one helper's laptop minutes. All minutes are estimates",
             "(one far side is 4 min of card at 8 million rays). Writing each row's own tick is not counted.",
             "\"Settles\" means the experiment gives the number that the row's own test asks for; a few rows will stay open after it.",
             "Row ids are in test_groups.json. Made and checked by sim/lab/upstairs_groups.py (every test row in exactly one group).",
             f"Card total is {sum(G[c][2] for c in order)} min. MOVERS and the people part of SENSORPLAN need the PEOPLE files first. "
             "Card order by rows per card minute "
             "(PEOPLE counts the MOVERS rows it unlocks):",
             
             ", ".join(f"{c} {G[c][2]} min" for c in card_order) + ".", disk, ""]
    for n, c in enumerate(order, 1):
        title, owner, card, lap, do, tick, out = G[c]
        top = collections.Counter(r.rsplit(".", 1)[0] for r in groups[c]).most_common(3)
        cost = " + ".join(x for x in (f"card {card} min" if card else "", "readers 30 min" if c == "READING" else "", f"laptop {lap} min") if x)
        if c == "PLANMATCH":
            held = sum("not allowed" in answers[r]["t"] for r in groups[c])
            do = f"Needs hex's yes first: {held} of its rows say the exact-plan track is not allowed yet. " + do
        lines += [f"## {n}. {c}: {title}", f"{len(groups[c])} rows, {rate(c):.2f} a minute. {owner}. {cost}. Mostly " + ", ".join(f"{s} ({k})" for s, k in top) + ".",
                  f"- Do: {do}", f"- Tick: {tick}.", f"- Rule out: {out}.", ""]
    for c in ("REAL", "HEX"):
        title, owner, _, _, do, _, _ = G[c]
        top = collections.Counter(r.rsplit(".", 1)[0] for r in groups[c]).most_common(4)
        lines += [f"## {c}: {title} ({len(groups[c])} rows)", f"{do} Mostly " + ", ".join(f"{s} ({k})" for s, k in top) + ".", ""]
    open(OUT + ".md", "w").write("\n".join(lines))

    card_total = sum(G[c][2] for c in order)
    print(f"{len(rows)} test rows, {len(experiments)} experiments, card {card_total} min, laptop {sum(G[c][3] for c in order)} min")
    for n, c in enumerate(order, 1):
        print(f"{n:2d} {c:10s} {len(groups[c]):3d} rows  {rate(c):.2f}/min  card {G[c][2]:3d} laptop {G[c][3]:2d}  {G[c][1]}")
    print("card order:", [(c, G[c][2], round(gain(c), 2)) for c in card_order])
    print("REAL", len(groups["REAL"]), "HEX", len(groups["HEX"]), "| named rows no longer marked test:", stale, file=sys.stdout)


if __name__ == "__main__":
    main()
