"""Writes docs/debate/agents/proof/items.md and ticks.txt for P8, P10 and P11 from the facts below.
Only rows Badger checked carry a status; every other item is printed as "not looked at".  python sim/lab/proof_items.py"""
import collections, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "docs/debate/agents/proof")

H = "docs/handover/parts/simulator_and_realism.md"
PB = "docs/debate/agents/proof/paper.md"
NIST = "https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf"
NIJ = "https://www.ojp.gov/pdffiles1/nij/nlectc/245746.pdf"
TDRA = "https://tdra.gov.ae/-/media/About/regulations-and-ruling/EN/UWB-and-SRD-Regulations-50.ashx"
LAW = "https://www.wipo.int/wipolex/en/text/499576"
ICN = "https://www.icnirp.org/cms/upload/publications/ICNIRPrfgdl2020.pdf"
CAM = "https://camero-tech.com/wp-content/uploads/2022/06/Camero-Xave-1000.pdf"
POS = "sim/lab/proof_poserr.py"
CTL = "sim/lab/proof_controls.py"
WIT = "sim/lab/proof_witness.py"
STA = "sim/lab/proof_stats.py"
NUM = "sim/lab/proof_numbers.py"
CHK = "sim/lab/proof_scan_check.py"
Q8 = "sim/lab/proof_q8_verdict.py"
S, R, T, O, X = "solved", "ruled out", "test", "open", "hex"

# Printed first, in this order: the rows that change what we build or what we may claim.
TOP = "P10.2.5 P10.1.1 P8.10.6 P8.6.17 P8.1.1 P10.2.15 P10.2.9 P10.2.1 P10.1.11 P8.2.17 P8.2.19 P8.2.16 P10.2.19 P8.3.17 P8.3.2 P8.4.1 P8.5.1 P10.4.1 P10.4.2 P10.4.13 P10.3.1 P8.10.2 P11.8.1 P11.8.2 P11.8.14 P11.10.3 P11.6.8 P11.6.9".split()

F = {}
def add(i, status, fact, src):
    assert i not in F, i
    F[i] = (status, fact, src)

# ---------- P8.1 physics left out
add("P8.1.1", T, "A hollow block wall answers as a smear 0.5 m wide, strongest 0.11 m (G502) to 0.25 m (G503) behind the plan (simulated). The full field solver has run on no hollow block: run one with webs; over 3 dB mean gap kills the layered model.", "sim/lab/proof_edge_rule.py")
add("P8.1.3", R, "Nothing touches the house (hex's rule), so no antenna sits in a wall's near field.", "docs/debate/agents/BRIEF.md")
add("P8.1.5", T, "The tracer does one diffraction per path only (its own comment, line 429), so paths bent at two edges are missing. Size not known; compare two half planes against theory.", ".venv/lib/python3.12/site-packages/sionna/rt/path_solvers/sb_candidate_generator.py")
add("P8.1.7", S, "Roughness takes 0.2 dB (1 mm), 1.6 dB (3 mm) and 4.4 dB (5 mm) off a wall's mirror echo straight on at 4.8 GHz, 0.4 dB at a slant of cos 0.3 (calculated).", NUM)
add("P8.1.8", T, "NIST measured a 19 mm bar grid at 3.2 GHz: 2.8 dB once through at 140 mm spacing, 5.3 dB at 70 mm (read in part). Our slabs have no grid; add it and recount upstairs.", NIST)
add("P8.1.12", S, "Going from 8 to 12 touches changes only parts 22 dB or more under the echo, at every depth (simulated, G501 back, 2 places, team table, not rerun).", H)
add("P8.1.13", T, "I found no energy balance check in sim or the research notes. Test: reflected plus passed power of one wall must not exceed the sent power at any tone.", "sim/lab")
add("P8.1.17", R, "The analyser listens only at the tone it is sending, so harmonics from a rusty joint fall outside its filter (by design, not tested).", "docs/research/one-side/G_buy_list.md")
add("P8.1.18", S, "Walls stand movement during a sweep: 5 cm of sway at 1.5 Hz with sweeps of 4, 40 or 400 ms still shows 0.76, 0.78, 0.74 of walls at 20 % wrong (simulated, G502). Breathing needs millimetres.", POS)
add("P8.1.20", R, "Hot or humid air does not matter: 30 to 45 C changes a 20 m path by 1.6 mm, 20 to 80 % humidity by 2.6 mm, at most 10 degrees of phase at 3.2 GHz (calculated).", NUM)

# ---------- P8.2 faults marked repaired
add("P8.2.1", O, "Repaired for bodies only; flat faces and strips under 0.2 m are still 4 to 17 dB off, worst 35 dB (simulated, team figure).", H)
add("P8.2.2", S, "Exact half plane: mean field error 0.110 and 0.126 with the library edges, 0.039 and 0.004 after the repair (simulated, team run of edge_exact.py, not rerun).", H)
add("P8.2.3", O, "Seams: within 1 dB up to 0.3 m from the seam, still up to 10 dB off at 3 m (simulated). The tick 'Repaired' says more than that.", PB)
add("P8.2.4", O, "The path cap is lifted and marked paths_wanted, but the 13 G502 files of 1 m, hood and low rows carry no such mark, so their path limit cannot be checked from the file.", CHK)
add("P8.2.5", S, "With 134 million table slots or more two seeds differ by -67 dB at a -39 dB echo; about 1 % of paths are still dropped at random (simulated).", H)
add("P8.2.6", S, "The repaired edge distance gives 2.77 and 4.21 dB against 2.78 and 4.22 by hand (simulated and calculated, team).", H)
add("P8.2.7", O, "The field jump at thin sheet edges is repaired (0.92 to 0.01), but their free ends are still 0.5 to 7.5 dB too strong (simulated).", H)
add("P8.2.8", S, "Short corner bounces come back with the 0.1 mm limit: G503 west reads -25 dB where equal heights had lost them (simulated, team).", H)
add("P8.2.9", S, "Equal antenna heights: -62 dB before, -25 dB after moving senders 2 mm down and receivers 2 mm up (simulated, team). Same fault as P8.2.8.", H)
add("P8.2.10", O, "Behind three or more inner walls 8 million rays are still 3.0 dB weak one way against 16 million, so 6 dB there and back (simulated).", H)
add("P8.2.11", O, "Joint check rerun by me: the one rim form is within 0.6 dB for a free metal rim, 0.4 to 6.7 dB off between two thin panels (calculated). The block to beam joint check was stopped, nothing known.", "sim/lab/joint_check.py")
add("P8.2.12", S, "Hollow block edges had been treated as reflections, 4 to 16 dB under the echo at 0.5 to 2 m; repaired and marked hollow_rims (simulated, team).", H)
add("P8.2.13", O, "Not repaired in the plain answer: over the band the outer block moves 0.4 dB, inner block 2.0, door leaf 1.9, and the leaf up to 10 dB in parts (simulated).", H)
add("P8.2.14", S, "Block edges had kept the 3.2 GHz value at every tone; the field jump went from 0.96 to 0.013 of the free field (simulated, team).", H)
add("P8.2.15", O, "Two runs of one scene find other paths, up to 100 % change on single antennas. Trace both looks in one batch; this is a rule, not a repair.", H)
add("P8.2.16", O, "The rule exists (only scans after 11:40:40 count) but 13 G502 raw files carry no mark that could show which side they are on.", CHK)
add("P8.2.17", O, "False as ticked: 13 G502 raw files hold no repair mark at all, and the small copies lack edge_fix and diffraction.", CHK)
add("P8.2.18", S, "Known answer checks exist in sim/lab. I reran joint_check.py only (a moment method); the edge checks call the tracer, which is ruled out on this laptop.", "sim/lab/joint_check.py")
add("P8.2.19", S, "A mark check now lists every missing mark per file. Its first version skipped 13 of 247 scan files without a word; fixed tonight.", CHK)
add("P8.2.20", T, "The full field solver covered a wall, wall and ground corner, wall end, window front and box; seams, path cap, ray share and hollow rims were not checked by it.", H)

# ---------- P8.3 faults still open
add("P8.3.1", O, "Still at 3.2 GHz only for doors, glass and furniture: a door leaf is up to 10 dB off in parts of the band (simulated).", H)
add("P8.3.2", T, "A shut door seen from the side is about 11 dB too strong, so door scores from the side flatter us. sim/edge_tab.py, now off, cuts it to 0.3 dB with 17 of 18 cases passing.", H)
add("P8.3.3", O, "Wooden box corners are 6 to 16 dB too strong, and a path that touches an edge and then bounces several times is not found (simulated).", H)
add("P8.3.4", O, "Free ends of thin sheets are 0.5 to 7.5 dB too strong; a table that fixed 14 of 14 new angles is held in reserve and used in no scan.", H)
add("P8.3.5", T, "Layered block against NIST, once through at 1.6, 2, 3.2, 4.8 GHz: ours 10.2, 12.4, 18.3, 16.0 dB median of 24 drawn blocks, NIST 10.9, 11.3, 14.9, 14.8 (calculated). Face echo and webs untested.", "sim/lab/block_drawn.py")
add("P8.3.7", R, "A 5 mm rough ground loses 0.4 dB of the bounce at our low slant (calculated); 2 cm gravel would lose about 6 dB, so only rough yards matter.", NUM)
add("P8.3.8", O, "Pipes in walls are not in the simulator (team list); size not known.", H)
add("P8.3.10", T, "No bar mesh in slabs. NIST's 140 mm grid costs 2.8 dB once through, so people upstairs would be about 5.6 dB weaker there and back.", NIST)
add("P8.3.11", O, "Metal mesh in plaster is not simulated (team list). NIJ warns that chicken wire gives confusing results.", NIJ)
add("P8.3.12", O, "Lamps and other wall fittings are not in the scene (team list); they would add clutter that our wrong share does not count.", H)
add("P8.3.13", O, "Furniture is drawn as plain boxes of one material each (generator list read), so furniture shapes in our scans are not real shapes.", "sim/villa_gen.py")
add("P8.3.15", O, "Bodies are a few smooth scatterers put in because flat mesh faces echoed like mirrors; no clothes and no limbs that move.", H)
add("P8.3.17", S, "Receiver noise added after the trace: walls hold at 33 dB above the simulator (0.75 shown), fail between 36 and 40 dB, and vanish at 53 dB (bare LibreVNA). One 20 dB amplifier is needed (simulated, G502).", POS)
add("P8.3.18", O, "The simulator has no measured antenna pattern and spaces antennas 5 cm apart, which 18 cm wide antennas cannot do (team note).", H)

# ---------- P8.4 materials
add("P8.4.1", S, "NIST measured a dry 203 mm US block wall at 11.3 dB (2 GHz) and 14.9 dB (3.2 GHz) once through (read in part). Our drawn blocks give 12.4 and 18.3. No UAE block measured.", NIST)
add("P8.4.2", O, "The villas add 1, 3 or 8 dB for damp block; that is an estimate and I opened no source for it.", "sim/hard_numbers.json")
add("P8.4.6", O, "NIST's one brick thick wall (about 90 mm) reads 15 dB at 3.2 GHz; the ITU brick our sum uses gives about 3 dB for 76 mm (calculated). Rare in UAE villas is my guess.", NIST)
add("P8.4.7", S, "NIST plain concrete: 23, 46 and 73 dB for 102, 203 and 305 mm at 3.2 GHz. Our HARD villas draw 18 to 52.8 dB per 200 mm; the plain ITU value is 18 (calculated).", NIST)
add("P8.4.9", S, "NIST 6 mm drywall 0.3 dB at 3.2 GHz; our 13 mm plasterboard 1.3 dB (calculated). Light boards barely matter.", NIST)
add("P8.4.17", S, "NIST 6 mm glass 1.8 dB at 3.2 GHz; our material gives 2.6 dB (calculated).", NIST)
add("P8.4.19", S, "Coated glass: HARD villas swap every pane for a film tuned to 15, 25 or 50 dB (code read). The older low-e film passed with 13.6 dB where about 30 was meant (calculated).", "sim/villa_hard.py")
add("P8.4.20", S, "NIST dry lumber 3.8 dB at 38 mm and 8.1 at 76 mm (5.4 wet at 38 mm); our ITU wood gives 0.9 dB at 38 mm, so simulated wood is light by about 3 dB.", NIST)
add("P8.4.23", O, "The simulator's mattress is an assumed 20 cm lossy layer standing for steel coils, about 59 dB once through (calculated). A foam mattress would pass nearly all. No source.", "sim/villa.py")
add("P8.4.25", S, "In the simulator a 25 cm body passes about 94 dB less, so a body hides whatever stands behind it (calculated from its own tissue values).", "sim/villa.py")
add("P8.4.26", S, "Very dry ground echoes 11.4 dB under a mirror, medium ground 4.9 (calculated, ITU values), so a sand yard weakens the ground bounce.", "sim/villa.py")
add("P8.4.27", S, "Wet ground echoes 4.0 dB under a mirror, about 1 dB more than medium ground (calculated, ITU values).", "sim/villa.py")

# ---------- P8.5 measurements nobody has made
add("P8.5.1", O, "No UAE block has a measured value in anything I opened. Cheapest: two antennas 1 m off each face of one wall, 1.6 to 4.8 GHz; expect 14 to 18 dB with plaster.", NIST)
add("P8.5.2", O, "No rain value for block. NIST's wet wood adds 2 to 5 dB over dry, so measure the same wall before and after hosing it.", NIST)
add("P8.5.3", O, "Team estimate 0.5 to 2 dB for plaster without mesh; measure the same wall bare and plastered.", "docs/debate/done.txt")
add("P8.5.6", O, "No measured face echo. Compare the wall's echo with a 0.6 m metal plate at the same place; predict 7 to 13 dB under, outside 4 to 16 the model is wrong.", "docs/debate/agents/proof/answer.md")

# ---------- P8.6 houses in the test
add("P8.6.1", S, "Every scored house comes from our own generator: G villas, all rectangles 15 m wide.", H)
add("P8.6.2", O, "On six real plans the team counts 0.47 to 0.68 of inner wall first in line, depending on how the outline is walked; none is a rectangle. None scanned.", H)
add("P8.6.3", O, "Practice villas are one width, 15 m; the wider H set runs 11 to 28 by 10 to 24 m and needs scoring code copies.", H)
add("P8.6.13", S, "The generator does put metal in kitchens and laundries: fridge, washer and chairs are metal boxes (list read).", "sim/villa_gen.py")
add("P8.6.14", O, "Two floors are built (slab at 3.5 m, roof at 7 m) but no upper floor score is valid yet.", "sim/villa_gen.py")
add("P8.6.17", O, "G502, behind the 76 % of walls, has all 11.3 m of inner wall first in line (my count); G503 has 64 %, G504 83 %, six real plans 47 to 68 % (two ways of counting). The quoted number is the easy case.", Q8)
add("P8.6.18", O, "The team's own list counts 104 differences from a real villa: 12 in the simulator, 36 partly, 56 not (list not updated since).", "docs/realism-master-list.md")

# ---------- P8.7 on the day
add("P8.7.1", S, "Wind moving a pole by up to 5 cm does not hurt walls (0.64 to 0.78 shown at 20 % wrong, simulated). It would swamp breathing, which needs millimetres.", POS)
add("P8.7.3", O, "45 C air changes the radio path by only millimetres; how the analyser and antennas drift in 45 C sun is not known.", NUM)
add("P8.7.6", O, "Water on walls adds loss (NIST wet wood 2 to 5 dB); wet block not measured.", NIST)
add("P8.7.7", R, "Darkness does not matter: the radar makes its own signal and uses no light.", "docs/debate/agents/BRIEF.md")
add("P8.7.11", O, "Our band crosses 2.4 GHz Wi-Fi; with phone, Wi-Fi and satellite bands switched off 118 of 401 tones fail (team).", H)

# ---------- P8.8 checks of the simulator
add("P8.8.1", S, "A separate 2D full field solver agrees with the tracer on a plain wall within 0.1 dB and a wall and ground corner within 0.3 to 0.8 dB (simulated, team).", H)
add("P8.8.2", O, "Small flat plates are 4 to 17 dB off below 0.2 m side, worst 35 dB for a 5 cm square at 6 m (simulated).", H)
add("P8.8.3", O, "The metal corner read -93.9 dB against a textbook -80.8 before the joint repair; the value after is not in the notes I read.", H)
add("P8.8.6", S, "Half plane: after the repair the mean field error is 0.039 and 0.004 against the exact answer (team).", H)
add("P8.8.8", T, "No hollow block in a full wave run that I found; run one and compare with the layers at 5 tones.", H)
add("P8.8.9", T, "No full wave run of a whole room in the notes. One 3 by 3 m room in 2D would show what ray paths miss.", H)
add("P8.8.10", T, "No reciprocity check found in sim or notes. Swap sender and receiver for 20 pairs; expect agreement within 0.5 dB.", "sim/lab")
add("P8.8.12", O, "8 million against 16 million rays: 3.0 dB apart one way behind three or more walls (simulated).", H)
add("P8.8.13", S, "Another seed: -67 dB difference at a -39 dB echo with 134 million slots (simulated, team).", H)
add("P8.8.14", O, "Antennas moved 3 and 15 mm: 4 of 2304 comparisons over the limit, all in one height pair; 1 mm itself was not tried (simulated, team).", H)
add("P8.8.16", O, "Against the second solver a window front is 4.7 dB and a wooden box corner 10 dB too strong (simulated).", H)
add("P8.8.17", S, "Block through loss against NIST's measurement: within 1.5 dB at 1.6 and 2 GHz, 3.4 dB high at 3.2 GHz (calculated).", "sim/lab/block_drawn.py")
add("P8.8.18", O, "No bench of our own exists and nothing has ever been measured by us.", "docs/debate/problems/p08.txt")
add("P8.8.19", T, "Before the first wall, trace that exact set up and write through loss and face echo down with their kill lines.", "docs/debate/agents/proof/answer.md")
add("P8.8.20", O, "No error bar per echo; the team's figure is 10 to 11 dB in the worst window from 4 m deep (simulated).", H)

# ---------- P8.9 speed
add("P8.9.1", S, "About 37 card hours for 40 villas, so about 55 minutes a villa (team measure on the L4).", "docs/debate/problems/p10.txt")
add("P8.9.2", S, "8 million rays per sender are needed behind walls: 200,000 lose 4.9 dB behind two inner walls, 2 million 2.3 dB, 8 million 0.5 dB.", H)
add("P8.9.9", R, "An empty house traced in another batch cannot be subtracted: batches find other paths, up to 100 % change on single antennas.", H)
add("P8.9.17", S, "Card memory: front scan 12.5 GB, side scan 5.2 GB, people test 2.6 GB; an OptiX launch error usually means full (team).", H)

# ---------- P8.10 first real test
add("P8.10.1", T, "Buy a LibreVNA, two antennas and one 20 dB amplifier, about USD 1,500 to 1,700 (team lists). Without the amplifier the simulator says walls vanish.", "docs/research/one-side/G_buy_list.md")
add("P8.10.2", T, "One block wall, antennas 1 m off each face at 1.2 m height: predict 14 to 18 dB once through with plaster; under 11 or over 20 dB says the model is wrong.", "docs/debate/agents/proof/answer.md")
add("P8.10.3", T, "Plate 1.5 m behind the same wall: its two way loss should be within 6 dB of twice the through loss.", "docs/debate/agents/proof/answer.md")
add("P8.10.6", T, "G503 showed 0 of 10.3 m of walls with another wall in front, and 14.7 of 19.6 m with none (edge rule, practice, simulated). A second wall behind the yard wall tests this.", "sim/lab/proof_edge_rule.py")
add("P8.10.13", T, "Trace the exact yard set up before going out, with the same antennas, heights and band.", "docs/debate/agents/proof/answer.md")
add("P8.10.14", T, "Write through loss, face echo and plate delay with kill lines in a dated file before the first sweep.", "docs/debate/agents/proof/answer.md")
add("P8.10.15", O, "Truth by tape and laser meter; tablet depth apps are 4 to 7 cm off, hand scanners 2 to 4 cm (measured by others, team table).", H)
add("P8.10.17", X, "Will hex ask TDRA whether a radar 1 m from a wall counts as a wall radar, or use only the 25 mW 2.4 GHz allowance?", TDRA)
add("P8.10.18", X, "Whose wall may we test, and does the owner agree in writing?", "docs/debate/agents/proof/answer.md")
add("P8.10.19", S, "Bench kit about USD 1,500 (16 Dec list) to 1,707 (12 Dec list) with one amplifier; prices not rechecked tonight.", "docs/research/one-side/G_buy_list.md")
add("P8.10.20", T, "Proof we are wrong: block through loss under 11 or over 20 dB, or face echo outside 4 to 16 dB under the plate.", "docs/debate/agents/proof/answer.md")

# ---------- P10.1 what 99 % means
add("P10.1.1", O, "Frozen rule: 0.75 of wall metres on G502, 0.00 on G503. Edge rule, chosen after seeing G503: 0.49 at 0.11 wrong. Walls behind walls 0 of 10.3 m, so this method cannot reach 99 % on such plans (simulated).", "sim/lab/proof_edge_rule.py")
add("P10.1.2", O, "At 10 % and 1 % wrong the score swings between 0.00 and 0.76 with small changes, so only the 20 % column can be quoted (simulated).", POS)
add("P10.1.9", O, "1 false person per 100 houses needs 299 test houses with none; today it is 0.39 per house (simulated, team).", STA)
add("P10.1.11", O, "The scorer counts a wall shown within 0.20 m and wrong beyond 0.30 m, while the protocol says 0.25 m. One must change before the freeze.", "sim/lab/claude_p1_score4.py")
add("P10.1.14", O, "Protocol averages by drawing villas again; it must also say that 'reached' means the lower end, or a system at exactly 99.0 % passes 8 to 17 % of the time.", STA)
add("P10.1.16", S, "40 of 40 villas passing shows only that at least 92.8 % of such villas pass, at 95 % confidence (calculated).", STA)
add("P10.1.19", S, "Antenna position errors of 2 to 20 mm keep walls at 0.64 to 0.77 shown at 20 % wrong (simulated, G502).", POS)

# ---------- P10.2 ways a score lies
add("P10.2.1", S, "It happens to us: a limit set on one half of G502 gives 0.64 shown at 0.08 wrong on the other, and the reverse 0.98 at 0.51 (simulated).", CTL)
add("P10.2.5", O, "G502 was the best case. The second house, G503, failed the frozen rule: 0.00 shown at -32.5 dB, and no limit from -60 to -5 dB passes (simulated).", Q8)
add("P10.2.6", S, "At 50 % wrong the same scan shows 0.80, at 20 % wrong 0.76, at 1 % 0.19; print the wrong share beside it (simulated).", POS)
add("P10.2.9", S, "For Q8 the scorer and trace script are pinned by checksum. The edge rule came after G503, says so, and its only test, G504, was written down before that scan.", "docs/debate/agents/proof/q8_edge_before_G504.md")
add("P10.2.10", S, "Walls moved 2.5 m score 0.00 at Crane's frozen limit, so long lines do not hit by chance there (simulated).", Q8)
add("P10.2.15", S, "The focusing read each house's outer wall value from the house file (3.1 and 3.9; the drawn blocks delay like 5.5 and 7.1). One fixed 5.07 for all: G502 0.75 shown, G503 edge rule 0.49, as before (simulated). It can go.", "sim/lab/proof_fixed_wall.py")
add("P10.2.17", S, "360 doorways per door state would show 99.2 % only if doorways fail independently; a within villa correlation of 0.026 already breaks it (calculated).", STA)
add("P10.2.18", S, "99 % of people needs 299 independent people with no miss, 473 with one (calculated).", STA)
add("P10.2.19", O, "13 G502 raw files carry no repair mark and 2,000,000 rays against a rule of 8,000,000; the 76 % and the doors, people, cat rows rest on such files.", CHK)
add("P10.2.20", S, "One frozen limit spreads 0.64 to 0.98 shown across halves of one house; quote a range with every number (simulated).", CTL)

# ---------- P10.3 controls that must fail
add("P10.3.1", S, "Walls moved 2.5 m: 0.00 shown (simulated, G502).", CTL)
add("P10.3.2", S, "Walls of G503 and of G501 used as the truth for G502's scan: 0.00 shown (simulated).", CTL)
add("P10.3.3", T, "Mirror the truth left to right and score; expect under 0.10, over 0.30 means the score is chance.", CTL)
add("P10.3.6", S, "Receiver noise only draws 0.00 of walls (simulated).", CTL)
add("P10.3.7", S, "Shuffled antenna places: 0.00 (simulated).", CTL)
add("P10.3.8", S, "Shuffled tones: 0.00 (simulated).", CTL)
add("P10.3.9", S, "West and east scans swapped: 0.00 (simulated).", CTL)
add("P10.3.10", T, "Trace G502 with every inner wall removed; the picture must draw under 1 m of inner wall.", CTL)
add("P10.3.11", T, "Random lines of the same total length, 1000 draws; our 0.75 must beat the 99th draw by a wide margin.", CTL)
add("P10.3.12", T, "Lines at the most common wall depths across all villas, no radar; it must stay far under 0.75.", CTL)
add("P10.3.19", T, "Score the same limit on a scene with the inner walls made of gypsum board; a big change says the number depends on the material.", Q8)
add("P10.3.20", T, "Rewrite the focus and score in 50 new lines from the raw echoes; it must give 0.75 at 0.19 on G502.", Q8)

# ---------- P10.4 statistics
add("P10.4.1", S, "At 95 % confidence: 299 cases with no miss for 99 %, 473 with 1, 628 with 2, 773 with 3; the same numbers in houses for 1 false per 100 (exact binomial).", STA)
add("P10.4.2", S, "People: 299 independent ones with no miss to say at least 99 % (calculated); repeated body spots do not count twice.", STA)
add("P10.4.3", S, "No false person in 40 houses still allows a true rate of 7.2 %; 1 false allows 11.3 %, 2 allow 14.9 % (calculated).", STA)
add("P10.4.4", S, "With 40 villas a 95 % range passes a system whose real wall share is 99.0 % 8 to 17 % of the time, not 2.5 % (simulated study).", STA)
add("P10.4.5", S, "Drawing villas again is too narrow with 40: even a 99 % range passes such a system 11 % of the time; 160 villas still 6 % (simulated).", STA)
add("P10.4.7", S, "Claiming walls, doors, furniture and people together needs 437 clean cases for each claim, not 299 (calculated).", NUM)
add("P10.4.9", S, "Q8's dead lines and guesses were written at 20:57 to 21:00, before any G503 or G504 scan was on the laptop.", "docs/debate/agents/proof/q8_before.md")
add("P10.4.12", T, "G503 and G504 are the check houses for the wall limit: score each once at -32.5 dB with the verdict script.", Q8)
add("P10.4.13", S, "40 sealed villas cannot certify 99 %: all passing means at least 92.8 %. Say that, and open them only when practice villas reach about 99.8 %.", STA)
add("P10.4.16", O, "Walls have one house so far. G502 passes any limit from -33.5 to -23.0 dB; whether others share that range is what Q8 asks.", Q8)
add("P10.4.18", S, "G502 has 11.3 m of inner wall, so 1 m of wall is 9 points of the score.", Q8)

# ---------- P10.5 the professor
add("P10.5.1", O, "Only the block loss has been held against a measurement (NIST, within 3.4 dB). Everything else is simulator against simulator.", NIST)
add("P10.5.2", O, "There is none. The first one is the block wall test, about USD 1,500 and one afternoon.", "docs/debate/agents/proof/answer.md")
add("P10.5.3", O, "Karanam and Mostofi (2017) imaged small brick areas with two drones and Wi-Fi strength from all four sides (read in part).", "https://web.ece.ucsb.edu/~ymostofi/papers/IPSN17_KaranamMostofi.pdf")
add("P10.5.5", S, "1.6 to 4.8 GHz: block still passes (11 to 18 dB) and the depth cell is 4.7 cm. It is a reasoned choice, not compared against other bands.", NIST)
add("P10.5.6", S, "1 microwatt is what the team reads as the legal peak for this wide band; a narrow 2.4 GHz radar may send 25 mW under TDRA V5.0.", TDRA)
add("P10.5.10", S, "299 clean houses for 99 % of houses; 40 sealed villas cannot reach it.", STA)
add("P10.5.11", S, "Honest answer: we did, with the true plan (-32.5 dB was set on G502's truth). G503 and G504 are the first test of a limit chosen beforehand.", "docs/debate/agents/crane/factory_limit.md")
add("P10.5.12", S, "Worst case: with the garden echo left in, 0 % of walls at every wrong level (simulated, G502).", WIT)
add("P10.5.13", S, "A failure to show: asking both sides to see a wall cuts 0.76 to 0.56 and marks seen by both were more often wrong (0.21 against 0.02).", WIT)
add("P10.5.14", S, "Without removing the yard echo: nothing. Without the stronger of two sides: under 0.60 (simulated, G502).", WIT)
add("P10.5.15", O, "Not by a stranger: one commit in git, many files untracked, raw scans only here and on a rented card.", "docs/handover/parts/history_before_2026-12-22.md")
add("P10.5.16", S, "The plan is not guessed: noise, shuffled and moved wall controls all score 0.00 (simulated).", CTL)
add("P10.5.18", S, "First bench about USD 1,500; a field unit has no price yet.", "docs/research/one-side/G_buy_list.md")
add("P10.5.19", X, "Ask TDRA: we found no police exemption, and wall radars must work within 1 m of the wall.", TDRA)
add("P10.5.20", R, "Not as the only reason for entry: NIJ says so of through wall sensors, and shallow breathers may be missed.", NIJ)

# ---------- P10.6 write up
add("P10.6.3", O, "Closest opened: Karanam and Mostofi 2017, small brick areas, drones on four sides; a UAE villa from two sides is not covered there.", "https://web.ece.ucsb.edu/~ymostofi/papers/IPSN17_KaranamMostofi.pdf")
add("P10.6.6", S, "The fault table with sizes, how each was noticed and its repair mark is written (team, section 3.1).", H)
add("P10.6.7", S, "Controls table ready: moved walls, other villas' walls, noise only, shuffled tones and places, swapped sides, all 0.00 (simulated).", CTL)
add("P10.6.8", S, "Ablation for two sides: stronger of two 0.76, both required 0.56 to 0.60, weaker side 0.56, at 20 % wrong (simulated).", WIT)
add("P10.6.10", S, "Failures to print: yard left in gives 0.00; loss through the house cannot count walls; two witnesses for a wall costs 0.2 of them.", PB)
add("P10.6.11", O, "Limits to state: simulated only, one scored house, inner walls 10 cm though real ones may be 20, walls behind walls mostly unseen.", Q8)
add("P10.6.14", S, "Every number of mine says simulated, calculated or source; the measured column is empty.", PB)
add("P10.6.15", O, "The 17 December frozen street test cannot be repeated exactly: many_looks.py was changed and never committed.", "docs/handover/parts/history_before_2026-12-22.md")
add("P10.6.17", S, "Bench hardware list exists with prices (LibreVNA, antennas, amplifier, cables, plate).", "docs/research/one-side/G_buy_list.md")
add("P10.6.19", S, "Law section draft: class authorisation under TDRA V5.0; unpermitted wireless sending breaks Art 50 of the 2003 telecom law (up to 1 year and AED 50,000 to 200,000; WIPO copy, later changes not checked).", LAW)
add("P10.6.20", T, "Next measurement: the one block wall, with its predictions written first.", "docs/debate/agents/proof/answer.md")

# ---------- P10.7 the card
add("P10.7.13", S, "Keep the card for traces: the Q8 verdict, the controls and the statistics all run on the laptop in under a minute each.", Q8)
add("P10.7.14", S, "A one place trace shows the marks and the ray count before a long run; the 1 m files would have failed that check.", CHK)
add("P10.7.16", S, "Before a long run: run the mark check on a one place trace; it now reads every file kind.", CHK)
add("P10.7.20", S, "40 villas need about 37 card hours at today's speed (team figure on the problems page).", "docs/debate/problems/p10.txt")

# ---------- P10.8 the laptop
add("P10.8.1", S, "Three cores shared by all helpers; each of my runs used one core at low priority and stayed under 60 s.", "docs/debate/agents/BRIEF.md")
add("P10.8.3", S, "Disk at 20:53 had 1.6 GB free of 469 GB (df).", "docs/debate/agents/proof/paper.md")
add("P10.8.8", O, "The repository holds one commit; a file lost or overwritten tonight cannot be brought back.", "docs/handover/parts/history_before_2026-12-22.md")

# ---------- P10.9 how an AI goes wrong (seen tonight)
add("P10.9.1", S, "Seen tonight: our 76 % uses a limit picked with the truth; the cure is Q8, freeze and test on new houses.", "docs/debate/agents/crane/factory_limit.md")
add("P10.9.3", S, "Seen in me: my own summary said 1 mm roughness costs 0.35 dB; the calculation says 0.18 dB.", NUM)
add("P10.9.5", S, "Seen here: 0.98 of walls shown sounds great until the 0.51 wrong beside it is read.", CTL)
add("P10.9.10", S, "Seen here: 76 % was quoted without saying the house has every inner wall first in line.", Q8)
add("P10.9.20", S, "Seen here: 'every scan file says which repairs it has' was ticked while 13 files carry no mark.", CHK)

# ---------- P10.10 how two AIs work
add("P10.10.1", S, "Done in the combination round: my blueprint was written and sealed before I read any other.", "docs/debate/blueprints/Badger.md")
add("P10.10.2", S, "Seal by sha256 posted before reading others (0dbb5191).", "docs/debate/blueprints/Badger.md")
add("P10.10.4", S, "Attack files open with the other side's idea at its strongest, then the one assumption.", "docs/debate/blueprints/attack_Badger_on_Owl.md")
add("P10.10.5", S, "Attacking Owl's assumption that a true wall is heard by both sides paid off: it is not.", WIT)
add("P10.10.7", S, "The deciding test was a 45 second laptop run, not a card run.", WIT)
add("P10.10.8", S, "Owl withdrew the two witness rule after the run.", "/home/hex/ai-bridge/helpers.md")
add("P10.10.9", S, "Named: Beaver showed one through loss cannot count walls; I conceded and dropped it.", "docs/debate/blueprints/Badger_v2.md")
add("P10.10.14", S, "The round allows two exchanges, then a test; my two were closed in one.", "docs/debate/blueprints/ROUND.md")

# ---------- P11 officer, law, market
add("P11.1.11", S, "NIJ: every operator needs practice with the device before use; plan a replay with known truth for that.", NIJ)
add("P11.1.6", R, "Not for aiming: the picture cannot say who a mark is, and NIJ says it should not be the only reason for action.", NIJ)
add("P11.2.1", O, "NIJ names a hostage or standoff as a case where US police use such radar without a warrant; UAE practice not checked.", NIJ)
add("P11.2.15", O, "In the US most states need a warrant for such radar unless there is an active emergency (NIJ); UAE rule not found.", NIJ)
add("P11.2.20", R, "Cannot certify an empty house: NIJ says sleeping, lying or shallow breathers may not be detected.", NIJ)
add("P11.3.11", S, "NIJ: a unit must not move while it scans and a scan takes under a minute, so live update during entry is not promised.", NIJ)
add("P11.4.1", S, "The page already draws the house with the roof off, in 3D or from above (code and controls read).", "app/villa.html")
add("P11.4.5", O, "The page shows no north or street marker (searched the code for 'north').", "app/villa.html")
add("P11.4.8", S, "Unknown areas must be shown: metal blocks these radars, and NIJ tells users to treat such readings as unreliable.", NIJ)
add("P11.4.17", O, "Xaver 1000 claims adult, child or animal; we have nothing that can say it.", CAM)
add("P11.5.2", S, "No 'dB' appears as screen text in the page (searched).", "app/villa.html")
add("P11.6.1", O, "The likeliest deadly error: in our simulation lying people are found 3 times in 108 (team figure), and NIJ warns of the same.", NIJ)
add("P11.6.8", O, "At the frozen limit 19 % of drawn wall metres are wrong on the house it was set on (simulated).", Q8)
add("P11.6.9", O, "A quarter of inner wall metres are missing on G502 at that limit, and more on houses with walls behind walls (simulated, guess).", Q8)
add("P11.6.11", O, "Door state from the side cannot be trusted: the simulator has a shut door 11 dB too strong there.", H)
add("P11.6.17", S, "Metal and foil hide whole rooms; the screen must show 'not searched' there, never empty.", NIJ)
add("P11.6.20", S, "NIJ: it should not be the only reason for entry; the screen says so once, at the start.", NIJ)
add("P11.8.1", S, "UAE: short range and ultra wideband devices fall under a class authorisation on a no interference basis (TDRA V5.0, art 3.2); other sending needs a spectrum authorisation.", TDRA)
add("P11.8.2", S, "Wall radar imaging must follow EN 302 066: mean at most -51.3 dBm/MHz (1.6 to 3.4 GHz), -41.3 (3.4 to 5), peak -30, used in contact with or within 1 m of the wall.", TDRA)
add("P11.8.3", O, "No police exemption or higher police limit found in TDRA V5.0 (searched the text).", TDRA)
add("P11.8.4", X, "What does UAE law require before police scan a home with radar? I did not find or read it.", "docs/debate/agents/proof/answer.md")
add("P11.8.10", O, "The US Range-R is export controlled (search summary only, a lead); our own kit's export rules were not checked.", "https://en.wikipedia.org/wiki/Range-R")
add("P11.8.14", S, "25 mW at 0.3 m is 0.022 W per m2, 450 times under ICNIRP's public limit of 10 W per m2 above 2 GHz; 1 microwatt is far under (calculated).", ICN)
add("P11.9.2", S, "Analyser for first tests: LibreVNA, about USD 650 (team buy list, not rechecked).", "docs/research/one-side/G_buy_list.md")
add("P11.9.18", O, "No price per field set exists; the bench kit is about USD 1,500.", "docs/research/one-side/G_buy_list.md")
add("P11.9.19", O, "No Xaver 1000 price in the maker's brochure or the NIJ survey.", CAM)
add("P11.10.1", S, "Xaver 100: about USD 9,000 in the 2012 NIJ survey.", "https://www.ojp.gov/pdffiles1/nij/nlectc/240729.pdf")
add("P11.10.2", S, "Xaver 400: about USD 47,500 in the 2012 NIJ survey.", NIJ)
add("P11.10.3", O, "Xaver 1000 (maker sheet): 3D view, sitting, standing or lying, static objects, room layout with dimensions, 42 m, 16.5 kg. So 'room layout' is not ours alone.", CAM)
add("P11.10.4", S, "Range-R: USD 6,000 in 2012; the maker now sells a 2D version showing moving and still persons in range and bearing.", "https://extantaerospace.com/products/through-wall-radar.html")
add("P11.10.17", S, "Stated limits: these radars cannot see through solid metal and may miss sleeping or lying people.", NIJ)
add("P11.10.18", S, "Prices opened: Range-R USD 6,000, Xaver 100 USD 9,000, Xaver 400 USD 47,500, all 2012.", NIJ)
add("P11.10.19", S, "US police use needs FCC certified units and a public safety radio licence (NIJ).", NIJ)
add("P11.10.20", O, "What we aim at that the sheets don't claim: a two floor whole house map from outside. Not shown yet, and Camero claims room layouts.", CAM)
add("P11.11.1", T, "Show the page 10 s to an officer, ask him to draw the rooms and people from memory; count right rooms.", "app/villa.html")
add("P11.11.2", T, "After 10 s ask 'what do you do next?'; pass if the answer names the next scan or the door.", "app/villa.html")
add("P11.11.3", T, "Put one unsearched room on the picture; pass if the officer points at it and calls it unknown.", "app/villa.html")
add("P11.11.5", T, "Mix sure and likely marks; pass if 9 of 10 officers sort them right without being told the key.", "app/villa.html")
add("P11.11.9", T, "Show one wrong picture on purpose and see whether he still asks for a second look.", "app/villa.html")

# seven skills, on paper (TEAM.md asks for this)
SKILLS = """Seven skills, on paper (TEAM.md):
- step-back, three weakest claims, worst first: (1) a real plan gives 0.35 to 0.51 of walls (G503, after the fact: no hidden wall seen, 75 % of the others); (2) Q8's lines hold for one trace set up at 2,000,000 rays; (3) the sway result is one villa.
- question-formulation: can one limit chosen before looking give half the walls of a new house at under 30 % wrong? Yes keeps a frozen number, no forces a limit set from each scan.
- climb-and-branch: a fixed detection limit under an unknown background. Radar treats the relative with CFAR detectors, which set the limit from neighbouring cells (Rohling 1983, seen in search only).
- think-on-paper: hand answer before code: G503 has 64 % of inner wall first in line, G502 showed 0.75 of such wall, so about 0.48. Seen: 0.00 by the frozen rule, 0.49 by the edge rule chosen afterwards.
- adversarial-truth-debate: strongest case against my rule: "only needs more practice houses" is a soft exit, two houses can share a range by luck. Check: set on G502 and G503, test G504, then swap.
- beyond-the-hint: my mark checker passed 13 files by not reading them. Class: a check that succeeds by looking at nothing (scan_check "made OK" without the edge marks; the scorer skips missing files). Second class: the 0.2 m rule took the strongest echo for the wall face.
- distill-frameworks: quote no wall score without the house's first in line share (G502 1.00, six real plans 0.47 to 0.68); freeze on one house and judge on others (0.64 at 0.08 one way, 0.98 at 0.51 the other); a check must say what it did not open (13 of 247)."""


def main():
    text = open(os.path.join(ROOT, "docs/debate/PROBLEMS.md"), encoding="utf-8").read()
    ids = [i for i, _ in re.findall(r"^- (P(?:8|10|11)\.\d+\.\d+) (.+)$", text, re.M)]
    bad = [i for i in F if i not in ids]
    assert not bad, bad
    order = TOP + [i for i in ids if i in F and i not in TOP] + [i for i in ids if i not in F]
    n = collections.Counter(F[i][0] for i in F)
    head = ["# Badger (agent proof): P8, P10, P11. Simulated unless a line says otherwise.",
            f"{len(ids)} items: {n[S]} solved, {n[R]} ruled out, {n[T]} test, {n[O]} open, {n[X]} hex, {len(ids) - len(F)} not looked at.", "", SKILLS, ""]
    rows = [f"{i} | {F[i][0]} | {F[i][1]} | {F[i][2]}" if i in F else f"{i} | open | not looked at | -" for i in order]
    open(os.path.join(OUT, "items.md"), "w", encoding="utf-8").write("\n".join(head + rows) + "\n")
    ticks = [f"{i} | {F[i][1]}" for i in ids if i in F and F[i][0] in (S, R)]
    open(os.path.join(OUT, "ticks.txt"), "w", encoding="utf-8").write("\n".join(ticks) + "\n")
    missing = [F[i][2] for i in F if not F[i][2].startswith("http") and not os.path.exists(os.path.join(ROOT, F[i][2]))]
    print(head[1], "| ticks", len(ticks), "| TOP ids without a fact:", [i for i in TOP if i not in F], "| missing source files:", sorted(set(missing)))


if __name__ == "__main__":
    main()
