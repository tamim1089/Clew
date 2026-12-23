# Badger (agent proof): P8, P10, P11. Simulated unless a line says otherwise.
630 items: 111 solved, 9 ruled out, 45 test, 85 open, 4 hex, 2 hardware, 374 not looked at.

Seven skills, on paper (TEAM.md):
- step-back, three weakest claims, worst first: (1) a real plan gives 0.35 to 0.51 of walls (G503, after the fact: no hidden wall seen, 75 % of the others); (2) Q8's lines hold for one trace set up at 2,000,000 rays; (3) the sway result is one villa.
- question-formulation: can one limit chosen before looking give half the walls of a new house at under 30 % wrong? Yes keeps a frozen number, no forces a limit set from each scan.
- climb-and-branch: a fixed detection limit under an unknown background. Radar treats the relative with CFAR detectors, which set the limit from neighbouring cells (Rohling 1983, seen in search only).
- think-on-paper: hand answer before code: G503 has 64 % of inner wall first in line, G502 showed 0.75 of such wall, so about 0.48. Seen: 0.00 by the frozen rule, 0.49 by the edge rule chosen afterwards.
- adversarial-truth-debate: strongest case against my rule: "only needs more practice houses" is a soft exit, two houses can share a range by luck. Check: set on G502 and G503, test G504, then swap.
- beyond-the-hint: my mark checker passed 13 files by not reading them. Class: a check that succeeds by looking at nothing (scan_check "made OK" without the edge marks; the scorer skips missing files). Second class: the 0.2 m rule took the strongest echo for the wall face.
- distill-frameworks: quote no wall score without the house's first in line share (G502 1.00, six real plans 0.47 to 0.68); freeze on one house and judge on others (0.64 at 0.08 one way, 0.98 at 0.51 the other); a check must say what it did not open (13 of 247).

P10.2.5 | open | G502 was the best case. The second house, G503, failed the frozen rule: 0.00 shown at -32.5 dB, and no limit from -60 to -5 dB passes (simulated). | sim/lab/proof_q8_verdict.py
P10.1.1 | open | Frozen rule: 0.75 of wall metres on G502, 0.00 on G503. Edge rule, chosen after seeing G503: 0.49 at 0.11 wrong. Walls behind walls 0 of 10.3 m, so this method cannot reach 99 % on such plans (simulated). | sim/lab/proof_edge_rule.py
P8.10.6 | test | G503 showed 0 of 10.3 m of walls with another wall in front, and 14.7 of 19.6 m with none (edge rule, practice, simulated). A second wall behind the yard wall tests this. | sim/lab/proof_edge_rule.py
P8.6.17 | open | G502, behind the 76 % of walls, has all 11.3 m of inner wall first in line (my count); G503 has 64 %, G504 83 %, six real plans 47 to 68 % (two ways of counting). The quoted number is the easy case. | sim/lab/proof_q8_verdict.py
P8.1.1 | test | A hollow block wall answers as a smear 0.5 m wide, strongest 0.11 m (G502) to 0.25 m (G503) behind the plan (simulated). The full field solver has run on no hollow block: run one with webs; over 3 dB mean gap kills the layered model. | sim/lab/proof_edge_rule.py
P10.2.15 | solved | The focusing read each house's outer wall value from the house file (3.1 and 3.9; the drawn blocks delay like 5.5 and 7.1). One fixed 5.07 for all: G502 0.75 shown, G503 edge rule 0.49, as before (simulated). It can go. | sim/lab/proof_fixed_wall.py
P10.2.9 | solved | For Q8 the scorer and trace script are pinned by checksum. The edge rule came after G503, says so, and its only test, G504, was written down before that scan. | docs/debate/agents/proof/q8_edge_before_G504.md
P10.2.1 | solved | It happens to us: a limit set on one half of G502 gives 0.64 shown at 0.08 wrong on the other, and the reverse 0.98 at 0.51 (simulated). | sim/lab/proof_controls.py
P10.1.11 | open | The scorer counts a wall shown within 0.20 m and wrong beyond 0.30 m, while the protocol says 0.25 m. One must change before the freeze. | sim/lab/claude_p1_score4.py
P8.2.17 | open | False as ticked: 13 G502 raw files hold no repair mark at all, and the small copies lack edge_fix and diffraction. | sim/lab/proof_scan_check.py
P8.2.19 | solved | A mark check now lists every missing mark per file. Its first version skipped 13 of 247 scan files without a word; fixed tonight. | sim/lab/proof_scan_check.py
P8.2.16 | open | The rule exists (only scans after 11:40:40 count) but 13 G502 raw files carry no mark that could show which side they are on. | sim/lab/proof_scan_check.py
P10.2.19 | open | 13 G502 raw files carry no repair mark and 2,000,000 rays against a rule of 8,000,000; the 76 % and the doors, people, cat rows rest on such files. | sim/lab/proof_scan_check.py
P8.3.17 | solved | Receiver noise added after the trace: walls hold at 33 dB above the simulator (0.75 shown), fail between 36 and 40 dB, and vanish at 53 dB (bare LibreVNA). One 20 dB amplifier is needed (simulated, G502). | sim/lab/proof_poserr.py
P8.3.2 | test | A shut door seen from the side is about 11 dB too strong, so door scores from the side flatter us. sim/edge_tab.py, now off, cuts it to 0.3 dB with 17 of 18 cases passing. | docs/handover/parts/simulator_and_realism.md
P8.4.1 | solved | NIST measured a dry 203 mm US block wall at 11.3 dB (2 GHz) and 14.9 dB (3.2 GHz) once through (read in part). Our drawn blocks give 12.4 and 18.3. No UAE block measured. | https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf
P8.5.1 | open | No UAE block has a measured value in anything I opened. Cheapest: two antennas 1 m off each face of one wall, 1.6 to 4.8 GHz; expect 14 to 18 dB with plaster. | https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf
P10.4.1 | solved | At 95 % confidence: 299 cases with no miss for 99 %, 473 with 1, 628 with 2, 773 with 3; the same numbers in houses for 1 false per 100 (exact binomial). | sim/lab/proof_stats.py
P10.4.2 | solved | People: 299 independent ones with no miss to say at least 99 % (calculated); repeated body spots do not count twice. | sim/lab/proof_stats.py
P10.4.13 | solved | 40 sealed villas cannot certify 99 %: all passing means at least 92.8 %. Say that, and open them only when practice villas reach about 99.8 %. | sim/lab/proof_stats.py
P10.3.1 | solved | Walls moved 2.5 m: 0.00 shown (simulated, G502). | sim/lab/proof_controls.py
P8.10.2 | test | One block wall, antennas 1 m off each face at 1.2 m height: predict 14 to 18 dB once through with plaster; under 11 or over 20 dB says the model is wrong. | docs/debate/agents/proof/answer.md
P11.8.1 | solved | UAE: short range and ultra wideband devices fall under a class authorisation on a no interference basis (TDRA V5.0, art 3.2); other sending needs a spectrum authorisation. | https://tdra.gov.ae/-/media/About/regulations-and-ruling/EN/UWB-and-SRD-Regulations-50.ashx
P11.8.2 | solved | 20 m: wall radar may be used only in contact with or within 1 m of the wall (EN 302 066 V2.2.1 and the TDRA rules, quoted in our audit) and not from aircraft, so it does not cover 20 m. | docs/research/audit/04_link-budget-regulation.md, docs/hardware.md
P11.8.14 | solved | 25 mW at 0.3 m is 0.022 W per m2, 450 times under ICNIRP's public limit of 10 W per m2 above 2 GHz; 1 microwatt is far under (calculated). | https://www.icnirp.org/cms/upload/publications/ICNIRPrfgdl2020.pdf
P11.10.3 | open | Xaver 1000 (maker sheet): 3D view, sitting, standing or lying, static objects, room layout with dimensions, 42 m, 16.5 kg. So 'room layout' is not ours alone. | https://camero-tech.com/wp-content/uploads/2022/06/Camero-Xave-1000.pdf
P11.6.8 | open | At the frozen limit 19 % of drawn wall metres are wrong on the house it was set on (simulated). | sim/lab/proof_q8_verdict.py
P11.6.9 | open | A quarter of inner wall metres are missing on G502 at that limit, and more on houses with walls behind walls (simulated, guess). | sim/lab/proof_q8_verdict.py
P8.1.3 | ruled out | Nothing touches the house (hex's rule), so no antenna sits in a wall's near field. | docs/debate/agents/BRIEF.md
P8.1.5 | test | 20 m: over the garden wall the face below 1.9 to 2.6 m (2.8 m pole, G501 to G504) is reached only through the wall or by bending at two edges. The tracer bends a path once, so those routes are missing; size not known. | sim/lab/proof_numbers.py
P8.1.7 | solved | Roughness takes 0.2 dB (1 mm), 1.6 dB (3 mm) and 4.4 dB (5 mm) off a wall's mirror echo straight on at 4.8 GHz, 0.4 dB at a slant of cos 0.3 (calculated). | sim/lab/proof_numbers.py
P8.1.8 | test | NIST measured a 19 mm bar grid at 3.2 GHz: 2.8 dB once through at 140 mm spacing, 5.3 dB at 70 mm (read in part). Our slabs have no grid; add it and recount upstairs. | https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf
P8.1.12 | solved | Going from 8 to 12 touches changes only parts 22 dB or more under the echo, at every depth (simulated, G501 back, 2 places, team table, not rerun). | docs/handover/parts/simulator_and_realism.md
P8.1.13 | test | I found no energy balance check in sim or the research notes. Test: reflected plus passed power of one wall must not exceed the sent power at any tone. | sim/lab
P8.1.17 | ruled out | The analyser listens only at the tone it is sending, so harmonics from a rusty joint fall outside its filter (by design, not tested). | docs/research/one-side/G_buy_list.md
P8.1.18 | solved | Walls stand movement during a sweep: 5 cm of sway at 1.5 Hz with sweeps of 4, 40 or 400 ms still shows 0.76, 0.78, 0.74 of walls at 20 % wrong (simulated, G502). Breathing needs millimetres. | sim/lab/proof_poserr.py
P8.1.20 | ruled out | 20 m: a 50 m out-and-back path changes by 3.9 mm (30 to 45 C) and 6.6 mm (20 to 80 % humidity), at most 25 degrees at 3.2 GHz and only over hours (calculated). | sim/lab/proof_numbers.py
P8.2.1 | open | Repaired for bodies only; flat faces and strips under 0.2 m are still 4 to 17 dB off, worst 35 dB (simulated, team figure). | docs/handover/parts/simulator_and_realism.md
P8.2.2 | solved | Exact half plane: mean field error 0.110 and 0.126 with the library edges, 0.039 and 0.004 after the repair (simulated, team run of edge_exact.py, not rerun). | docs/handover/parts/simulator_and_realism.md
P8.2.3 | open | Seams: within 1 dB up to 0.3 m from the seam, still up to 10 dB off at 3 m (simulated). The tick 'Repaired' says more than that. | docs/debate/agents/proof/paper.md
P8.2.4 | open | The path cap is lifted and marked paths_wanted, but the 13 G502 files of 1 m, hood and low rows carry no such mark, so their path limit cannot be checked from the file. | sim/lab/proof_scan_check.py
P8.2.5 | solved | With 134 million table slots or more two seeds differ by -67 dB at a -39 dB echo; about 1 % of paths are still dropped at random (simulated). | docs/handover/parts/simulator_and_realism.md
P8.2.6 | solved | The repaired edge distance gives 2.77 and 4.21 dB against 2.78 and 4.22 by hand (simulated and calculated, team). | docs/handover/parts/simulator_and_realism.md
P8.2.7 | open | The field jump at thin sheet edges is repaired (0.92 to 0.01), but their free ends are still 0.5 to 7.5 dB too strong (simulated). | docs/handover/parts/simulator_and_realism.md
P8.2.8 | solved | Short corner bounces come back with the 0.1 mm limit: G503 west reads -25 dB where equal heights had lost them (simulated, team). | docs/handover/parts/simulator_and_realism.md
P8.2.9 | solved | Equal antenna heights: -62 dB before, -25 dB after moving senders 2 mm down and receivers 2 mm up (simulated, team). Same fault as P8.2.8. | docs/handover/parts/simulator_and_realism.md
P8.2.10 | open | Behind three or more inner walls 8 million rays are still 3.0 dB weak one way against 16 million, so 6 dB there and back (simulated). | docs/handover/parts/simulator_and_realism.md
P8.2.11 | open | Joint check rerun by me: the one rim form is within 0.6 dB for a free metal rim, 0.4 to 6.7 dB off between two thin panels (calculated). The block to beam joint check was stopped, nothing known. | sim/lab/joint_check.py
P8.2.12 | solved | Hollow block edges had been treated as reflections, 4 to 16 dB under the echo at 0.5 to 2 m; repaired and marked hollow_rims (simulated, team). | docs/handover/parts/simulator_and_realism.md
P8.2.13 | open | Not repaired in the plain answer: over the band the outer block moves 0.4 dB, inner block 2.0, door leaf 1.9, and the leaf up to 10 dB in parts (simulated). | docs/handover/parts/simulator_and_realism.md
P8.2.14 | solved | Block edges had kept the 3.2 GHz value at every tone; the field jump went from 0.96 to 0.013 of the free field (simulated, team). | docs/handover/parts/simulator_and_realism.md
P8.2.15 | open | Two runs of one scene find other paths, up to 100 % change on single antennas. Trace both looks in one batch; this is a rule, not a repair. | docs/handover/parts/simulator_and_realism.md
P8.2.18 | solved | Known answer checks exist in sim/lab. I reran joint_check.py only (a moment method); the edge checks call the tracer, which is ruled out on this laptop. | sim/lab/joint_check.py
P8.2.20 | test | The full field solver covered a wall, wall and ground corner, wall end, window front and box; seams, path cap, ray share and hollow rims were not checked by it. | docs/handover/parts/simulator_and_realism.md
P8.3.1 | open | Still at 3.2 GHz only for doors, glass and furniture: a door leaf is up to 10 dB off in parts of the band (simulated). | docs/handover/parts/simulator_and_realism.md
P8.3.3 | open | Wooden box corners are 6 to 16 dB too strong, and a path that touches an edge and then bounces several times is not found (simulated). | docs/handover/parts/simulator_and_realism.md
P8.3.4 | open | Free ends of thin sheets are 0.5 to 7.5 dB too strong; a table that fixed 14 of 14 new angles is held in reserve and used in no scan. | docs/handover/parts/simulator_and_realism.md
P8.3.5 | test | Layered block against NIST, once through at 1.6, 2, 3.2, 4.8 GHz: ours 10.2, 12.4, 18.3, 16.0 dB median of 24 drawn blocks, NIST 10.9, 11.3, 14.9, 14.8 (calculated). Face echo and webs untested. | sim/lab/block_drawn.py
P8.3.7 | ruled out | 20 m: the ground is seen at about 9 degrees, so 5 mm of roughness loses 0.1 dB and 2 cm gravel 1.7 dB of that bounce at 4.8 GHz (calculated). | sim/lab/proof_numbers.py
P8.3.8 | open | Pipes in walls are not in the simulator (team list); size not known. | docs/handover/parts/simulator_and_realism.md
P8.3.10 | test | No bar mesh in slabs. NIST's 140 mm grid costs 2.8 dB once through, so people upstairs would be about 5.6 dB weaker there and back. | https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf
P8.3.11 | open | Metal mesh in plaster is not simulated (team list). NIJ warns that chicken wire gives confusing results. | https://www.ojp.gov/pdffiles1/nij/nlectc/245746.pdf
P8.3.12 | open | Lamps and other wall fittings are not in the scene (team list); they would add clutter that our wrong share does not count. | docs/handover/parts/simulator_and_realism.md
P8.3.13 | open | Furniture is drawn as plain boxes of one material each (generator list read), so furniture shapes in our scans are not real shapes. | sim/villa_gen.py
P8.3.15 | open | Bodies are a few smooth scatterers put in because flat mesh faces echoed like mirrors; no clothes and no limbs that move. | docs/handover/parts/simulator_and_realism.md
P8.3.18 | open | 20 m: the antenna pattern has not been measured. The tracer uses its own model, and what a wall close to the antenna does to the pattern is unknown. | sim/lab/neon_hood_test.py
P8.4.2 | open | The villas add 1, 3 or 8 dB for damp block; that is an estimate and I opened no source for it. | sim/hard_numbers.json
P8.4.6 | open | NIST's one brick thick wall (about 90 mm) reads 15 dB at 3.2 GHz; the ITU brick our sum uses gives about 3 dB for 76 mm (calculated). Rare in UAE villas is my guess. | https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf
P8.4.7 | solved | NIST plain concrete: 23, 46 and 73 dB for 102, 203 and 305 mm at 3.2 GHz. Our HARD villas draw 18 to 52.8 dB per 200 mm; the plain ITU value is 18 (calculated). | https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf
P8.4.9 | solved | NIST 6 mm drywall 0.3 dB at 3.2 GHz; our 13 mm plasterboard 1.3 dB (calculated). Light boards barely matter. | https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf
P8.4.17 | solved | NIST 6 mm glass 1.8 dB at 3.2 GHz; our material gives 2.6 dB (calculated). | https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf
P8.4.19 | solved | Coated glass: HARD villas swap every pane for a film tuned to 15, 25 or 50 dB (code read). The older low-e film passed with 13.6 dB where about 30 was meant (calculated). | sim/villa_hard.py
P8.4.20 | solved | NIST dry lumber 3.8 dB at 38 mm and 8.1 at 76 mm (5.4 wet at 38 mm); our ITU wood gives 0.9 dB at 38 mm, so simulated wood is light by about 3 dB. | https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf
P8.4.23 | open | The simulator's mattress is an assumed 20 cm lossy layer standing for steel coils, about 59 dB once through (calculated). A foam mattress would pass nearly all. No source. | sim/villa.py
P8.4.25 | solved | In the simulator a 25 cm body passes about 94 dB less, so a body hides whatever stands behind it (calculated from its own tissue values). | sim/villa.py
P8.4.26 | solved | Very dry ground echoes 11.4 dB under a mirror, medium ground 4.9 (calculated, ITU values), so a sand yard weakens the ground bounce. | sim/villa.py
P8.4.27 | solved | Wet ground echoes 4.0 dB under a mirror, about 1 dB more than medium ground (calculated, ITU values). | sim/villa.py
P8.5.2 | open | No rain value for block. NIST's wet wood adds 2 to 5 dB over dry, so measure the same wall before and after hosing it. | https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf
P8.5.3 | open | Team estimate 0.5 to 2 dB for plaster without mesh; measure the same wall bare and plastered. | docs/debate/done.txt
P8.5.6 | open | No measured face echo. Compare the wall's echo with a 0.6 m metal plate at the same place; predict 7 to 13 dB under, outside 4 to 16 the model is wrong. | docs/debate/agents/proof/answer.md
P8.6.1 | solved | Every scored house comes from our own generator: G villas, all rectangles 15 m wide. | docs/handover/parts/simulator_and_realism.md
P8.6.2 | open | On six real plans the team counts 0.47 to 0.68 of inner wall first in line, depending on how the outline is walked; none is a rectangle. None scanned. | docs/handover/parts/simulator_and_realism.md
P8.6.3 | open | Practice villas are one width, 15 m; the wider H set runs 11 to 28 by 10 to 24 m and needs scoring code copies. | docs/handover/parts/simulator_and_realism.md
P8.6.13 | solved | The generator does put metal in kitchens and laundries: fridge, washer and chairs are metal boxes (list read). | sim/villa_gen.py
P8.6.14 | open | Two floors are built (slab at 3.5 m, roof at 7 m) but no upper floor score is valid yet. | sim/villa_gen.py
P8.6.18 | open | The team's own list counts 104 differences from a real villa: 12 in the simulator, 36 partly, 56 not (list not updated since). | docs/realism-master-list.md
P8.7.1 | test | 20 m: the 1 m result does not carry over. From 20 m the walls need each antenna's place to 6 to 12 mm along the line of sight (calculated), and taking the sway out with a 320 MHz band is only simulated. | docs/debate/agents/lynx/radio.md, docs/debate/agents/bat/radio_demand.md
P8.7.3 | open | 45 C air changes the radio path by only millimetres; how the analyser and antennas drift in 45 C sun is not known. | sim/lab/proof_numbers.py
P8.7.6 | open | Water on walls adds loss (NIST wet wood 2 to 5 dB); wet block not measured. | https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf
P8.7.7 | ruled out | Darkness does not matter: the radar makes its own signal and uses no light. | docs/debate/agents/BRIEF.md
P8.7.11 | open | Our band crosses 2.4 GHz Wi-Fi; with phone, Wi-Fi and satellite bands switched off 118 of 401 tones fail (team). | docs/handover/parts/simulator_and_realism.md
P8.8.1 | solved | A separate 2D full field solver agrees with the tracer on a plain wall within 0.1 dB and a wall and ground corner within 0.3 to 0.8 dB (simulated, team). | docs/handover/parts/simulator_and_realism.md
P8.8.2 | open | Small flat plates are 4 to 17 dB off below 0.2 m side, worst 35 dB for a 5 cm square at 6 m (simulated). | docs/handover/parts/simulator_and_realism.md
P8.8.3 | open | The metal corner read -93.9 dB against a textbook -80.8 before the joint repair; the value after is not in the notes I read. | docs/handover/parts/simulator_and_realism.md
P8.8.6 | solved | Half plane: after the repair the mean field error is 0.039 and 0.004 against the exact answer (team). | docs/handover/parts/simulator_and_realism.md
P8.8.8 | test | No hollow block in a full wave run that I found; run one and compare with the layers at 5 tones. | docs/handover/parts/simulator_and_realism.md
P8.8.9 | test | No full wave run of a whole room in the notes. One 3 by 3 m room in 2D would show what ray paths miss. | docs/handover/parts/simulator_and_realism.md
P8.8.10 | test | No reciprocity check found in sim or notes. Swap sender and receiver for 20 pairs; expect agreement within 0.5 dB. | sim/lab
P8.8.12 | open | 8 million against 16 million rays: 3.0 dB apart one way behind three or more walls (simulated). | docs/handover/parts/simulator_and_realism.md
P8.8.13 | solved | Another seed: -67 dB difference at a -39 dB echo with 134 million slots (simulated, team). | docs/handover/parts/simulator_and_realism.md
P8.8.14 | open | Antennas moved 3 and 15 mm: 4 of 2304 comparisons over the limit, all in one height pair; 1 mm itself was not tried (simulated, team). | docs/handover/parts/simulator_and_realism.md
P8.8.16 | open | Against the second solver a window front is 4.7 dB and a wooden box corner 10 dB too strong (simulated). | docs/handover/parts/simulator_and_realism.md
P8.8.17 | solved | Drawn block against NIST's measurement, middle of 24 drawn blocks: within 1.2 dB at 1.6, 2 and 4.8 GHz, 3.4 dB more loss at 3.2 GHz (calculated). | sim/lab/block_drawn.py, rerun 23 December; docs/debate/agents/raven/repairB_sources.txt
P8.8.18 | open | No bench of our own exists and nothing has ever been measured by us. | docs/debate/problems/p08.txt
P8.8.19 | test | Before the first wall, trace that exact set up and write through loss and face echo down with their kill lines. | docs/debate/agents/proof/answer.md
P8.8.20 | open | No error bar per echo; the team's figure is 10 to 11 dB in the worst window from 4 m deep (simulated). | docs/handover/parts/simulator_and_realism.md
P8.9.1 | solved | 20 m: one side at two antenna heights takes 3 to 5 minutes of card per pass of rays (177 s and 294 s in the log); with the 4 passes under test, about 12 to 20 minutes a side. | tools/colab/claude_queue/seen.txt
P8.9.2 | open | 20 m: 8 million rays a sender are not enough: two random seeds differ by -5 dB under the loudest inner echo behind 6 m (simulated). Aiming alone did not fix it; joined passes are under test. | results/neon/badger_far_check.txt, aim_check.txt, union_check.txt
P8.9.9 | ruled out | An empty house traced in another batch cannot be subtracted: batches find other paths, up to 100 % change on single antennas. | docs/handover/parts/simulator_and_realism.md
P8.9.17 | solved | Card memory: front scan 12.5 GB, side scan 5.2 GB, people test 2.6 GB; an OptiX launch error usually means full (team). | docs/handover/parts/simulator_and_realism.md
P8.10.1 | test | Buy a LibreVNA, two antennas and one 20 dB amplifier, about USD 1,500 to 1,700 (team lists). Without the amplifier the simulator says walls vanish. | docs/research/one-side/G_buy_list.md
P8.10.3 | test | Plate 1.5 m behind the same wall: its two way loss should be within 6 dB of twice the through loss. | docs/debate/agents/proof/answer.md
P8.10.13 | test | Trace the exact yard set up before going out, with the same antennas, heights and band. | docs/debate/agents/proof/answer.md
P8.10.14 | test | Write through loss, face echo and plate delay with kill lines in a dated file before the first sweep. | docs/debate/agents/proof/answer.md
P8.10.15 | open | Truth by tape and laser meter; tablet depth apps are 4 to 7 cm off, hand scanners 2 to 4 cm (measured by others, team table). | docs/handover/parts/simulator_and_realism.md
P8.10.17 | hex | Will hex ask TDRA whether a radar 1 m from a wall counts as a wall radar, or use only the 25 mW 2.4 GHz allowance? | https://tdra.gov.ae/-/media/About/regulations-and-ruling/EN/UWB-and-SRD-Regulations-50.ashx
P8.10.18 | hex | Whose wall may we test, and does the owner agree in writing? | docs/debate/agents/proof/answer.md
P8.10.19 | solved | Bench kit about USD 1,500 (16 Dec list) to 1,707 (12 Dec list) with one amplifier; prices not rechecked tonight. | docs/research/one-side/G_buy_list.md
P8.10.20 | test | Proof we are wrong: block through loss under 11 or over 20 dB, or face echo outside 4 to 16 dB under the plate. | docs/debate/agents/proof/answer.md
P10.1.2 | open | At 10 % and 1 % wrong the score swings between 0.00 and 0.76 with small changes, so only the 20 % column can be quoted (simulated). | sim/lab/proof_poserr.py
P10.1.9 | open | 1 false person per 100 houses needs 299 test houses with none; today it is 0.39 per house (simulated, team). | sim/lab/proof_stats.py
P10.1.14 | open | Protocol averages by drawing villas again; it must also say that 'reached' means the lower end, or a system at exactly 99.0 % passes 8 to 17 % of the time. | sim/lab/proof_stats.py
P10.1.16 | solved | 40 of 40 villas passing shows only that at least 92.8 % of such villas pass, at 95 % confidence (calculated). | sim/lab/proof_stats.py
P10.1.19 | solved | Antenna position errors of 2 to 20 mm keep walls at 0.64 to 0.77 shown at 20 % wrong (simulated, G502). | sim/lab/proof_poserr.py
P10.2.6 | solved | At 50 % wrong the same scan shows 0.80, at 20 % wrong 0.76, at 1 % 0.19; print the wrong share beside it (simulated). | sim/lab/proof_poserr.py
P10.2.10 | solved | Walls moved 2.5 m score 0.00 at Crane's frozen limit, so long lines do not hit by chance there (simulated). | sim/lab/proof_q8_verdict.py
| P10.2.17 | solved | G501 to G540 have 249 open inner doorways, clustered by villa, and even 249 independent ones with no miss would show only 98.8 % at 95 % confidence; 99 % needs about 298 (calculated). G501 to G505 have only 22, 11 of them on the ground floor. | sim/lab/otter_fix.py (docs/debate/agents/otter/fix_out.txt); docs/debate/audit/repair_B.txt count |
P10.2.18 | solved | 99 % of people needs 299 independent people with no miss, 473 with one (calculated). | sim/lab/proof_stats.py
P10.2.20 | solved | One frozen limit spreads 0.64 to 0.98 shown across halves of one house; quote a range with every number (simulated). | sim/lab/proof_controls.py
P10.3.2 | solved | Walls of G503 and of G501 used as the truth for G502's scan: 0.00 shown (simulated). | sim/lab/proof_controls.py
P10.3.3 | test | Mirror the truth left to right and score; expect under 0.10, over 0.30 means the score is chance. | sim/lab/proof_controls.py
P10.3.6 | solved | Receiver noise only draws 0.00 of walls (simulated). | sim/lab/proof_controls.py
P10.3.7 | solved | Shuffled antenna places: 0.00 (simulated). | sim/lab/proof_controls.py
P10.3.8 | solved | Shuffled tones: 0.00 (simulated). | sim/lab/proof_controls.py
P10.3.9 | solved | West and east scans swapped: 0.00 (simulated). | sim/lab/proof_controls.py
P10.3.10 | test | 20 m: with inner walls cut out, rule C draws nothing on the G502 front, 4.5 m on G502 west (all at the edge of the cut) and 10.7 m on the untouched G503 (simulated). The control fails on an unseen house. | docs/debate/agents/things/street_rules.md, sim/lab/crane_far_c.py
P10.3.11 | test | Random lines of the same total length, 1000 draws; our 0.75 must beat the 99th draw by a wide margin. | sim/lab/proof_controls.py
P10.3.12 | test | Lines at the most common wall depths across all villas, no radar; it must stay far under 0.75. | sim/lab/proof_controls.py
P10.3.19 | test | Score the same limit on a scene with the inner walls made of gypsum board; a big change says the number depends on the material. | sim/lab/proof_q8_verdict.py
P10.3.20 | test | Rewrite the focus and score in 50 new lines from the raw echoes; it must give 0.75 at 0.19 on G502. | sim/lab/proof_q8_verdict.py
P10.4.3 | solved | No false person in 40 houses still allows a true rate of 7.2 %; 1 false allows 11.3 %, 2 allow 14.9 % (calculated). | sim/lab/proof_stats.py
P10.4.4 | solved | With 40 villas a 95 % range passes a system whose real wall share is 99.0 % 8 to 17 % of the time, not 2.5 % (simulated study). | sim/lab/proof_stats.py
P10.4.5 | solved | Drawing villas again is too narrow with 40: even a 99 % range passes such a system 11 % of the time; 160 villas still 6 % (simulated). | sim/lab/proof_stats.py
P10.4.7 | solved | Claiming walls, doors, furniture and people together needs 437 clean cases for each claim, not 299 (calculated). | sim/lab/proof_numbers.py
P10.4.9 | solved | Q8's dead lines and guesses were written at 20:57 to 21:00, before any G503 or G504 scan was on the laptop. | docs/debate/agents/proof/q8_before.md
P10.4.12 | open | 20 m: G503 and G504 have been used as check houses and are used up; a new set (G531 to G540) is only proposed, none opened. | docs/debate/agents/finch/audit.md
P10.4.16 | open | 20 m: rule C passes G502 and fails the unseen G503 front (0.18 shown, 0.73 wrong), so one limit does not carry across houses (simulated). | Crane, chat 23:42; docs/debate/agents/crane/far_rules.md
P10.4.18 | solved | G502 has 11.3 m of inner wall, so 1 m of wall is 9 points of the score. | sim/lab/proof_q8_verdict.py
P10.5.1 | open | Only the block loss has been held against a measurement (NIST, within 3.4 dB). Everything else is simulator against simulator. | https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf
P10.5.2 | open | There is none. The first one is the block wall test, about USD 1,500 and one afternoon. | docs/debate/agents/proof/answer.md
P10.5.3 | open | Karanam and Mostofi (2017) imaged small brick areas with two drones and Wi-Fi strength from all four sides (read in part). | https://web.ece.ucsb.edu/~ymostofi/papers/IPSN17_KaranamMostofi.pdf
P10.5.5 | test | 20 m: 1.6 to 4.4 GHz draws as much as 1.6 to 4.8 on the aimed G502 scans (0.35 west, 0.30 front). Half bands there: 1.6 to 3.2 shows 0.39 (0.59 wrong) and 0.42 (0.21), while older scans showed almost nothing, so how narrow is not settled (simulated). 25 mW at 2.4 GHz, 80 MHz wide, draws nothing useful. | docs/debate/agents/lynx/now_out.txt, docs/debate/agents/lynx/band.md, docs/hardware.md
P10.5.6 | open | 20 m: the 1 microwatt figure was read from the table for unwanted emissions, not the in-band limit (audit B004, not re-checked by me), so it justifies nothing. At 20 m the only level found is 25 mW at 2.4 GHz. | docs/research/audit/20_end-to-end.md, docs/hardware.md
P10.5.10 | solved | 299 clean houses for 99 % of houses; 40 sealed villas cannot reach it. | sim/lab/proof_stats.py
P10.5.11 | solved | Honest answer: we did, with the true plan (-32.5 dB was set on G502's truth). G503 and G504 are the first test of a limit chosen beforehand. | docs/debate/agents/crane/factory_limit.md
P10.5.12 | test | 20 m: seen from 20 m outside, the garden wall stands between the antenna and the house. Rule C blanks 0.25 m each side of its depth; without that blank its copy draws 1.1 m on the west side (simulated). | Ibis, chat 23:48; sim/lab/crane_far_c.py
P10.5.13 | solved | A failure to show: asking both sides to see a wall cuts 0.76 to 0.56 and marks seen by both were more often wrong (0.21 against 0.02). | sim/lab/proof_witness.py
P10.5.14 | solved | Without removing the yard echo: nothing. Without the stronger of two sides: under 0.60 (simulated, G502). | sim/lab/proof_witness.py
P10.5.15 | open | Not by a stranger: one commit in git, many files untracked, raw scans only here and on a rented card. | docs/handover/parts/history_before_2026-12-22.md
P10.5.16 | solved | The plan is not guessed: noise, shuffled and moved wall controls all score 0.00 (simulated). | sim/lab/proof_controls.py
P10.5.18 | solved | First bench about USD 1,500; a field unit has no price yet. | docs/research/one-side/G_buy_list.md
P10.5.19 | hex | 20 m: the wall radar class needs the unit within 1 m of the wall, so ask TDRA for a police or rescue permit to send 1.6 to 4.8 GHz from 20 m. | docs/hardware.md
P10.5.20 | ruled out | 20 m: still so. From 20 m rooms are not shown reliably (simulated), so an empty picture is not proof of an empty house. | docs/debate/agents/crane/far_rules.md
P10.6.3 | open | Closest opened: Karanam and Mostofi 2017, small brick areas, drones on four sides; a UAE villa from two sides is not covered there. | https://web.ece.ucsb.edu/~ymostofi/papers/IPSN17_KaranamMostofi.pdf
P10.6.6 | solved | The fault table with sizes, how each was noticed and its repair mark is written (team, section 3.1). | docs/handover/parts/simulator_and_realism.md
P10.6.7 | solved | Controls table ready: moved walls, other villas' walls, noise only, shuffled tones and places, swapped sides, all 0.00 (simulated). | sim/lab/proof_controls.py
P10.6.8 | solved | Ablation for two sides: stronger of two 0.76, both required 0.56 to 0.60, weaker side 0.56, at 20 % wrong (simulated). | sim/lab/proof_witness.py
P10.6.10 | solved | Failures to print: yard left in gives 0.00; loss through the house cannot count walls; two witnesses for a wall costs 0.2 of them. | docs/debate/agents/proof/paper.md
P10.6.11 | open | Limits to state: simulated only, one scored house, inner walls 10 cm though real ones may be 20, walls behind walls mostly unseen. | sim/lab/proof_q8_verdict.py
P10.6.14 | solved | Every number of mine says simulated, calculated or source; the measured column is empty. | docs/debate/agents/proof/paper.md
P10.6.15 | open | The 17 December frozen street test cannot be repeated exactly: many_looks.py was changed and never committed. | docs/handover/parts/history_before_2026-12-22.md
P10.6.17 | solved | 20 m: the list exists: two bladeRF first, about USD 1,645, and antennas and poles only if the desk tests pass. | docs/hardware.md
P10.6.19 | open | 20 m: not settled. A search found only 25 mW at 2.4 GHz without a permit; customs was not checked, and the 320 MHz sway ruler does not fit in that band. | docs/hardware.md
P10.6.20 | test | Next measurement: the one block wall, with its predictions written first. | docs/debate/agents/proof/answer.md
P10.7.13 | solved | Keep the card for traces: the Q8 verdict, the controls and the statistics all run on the laptop in under a minute each. | sim/lab/proof_q8_verdict.py
P10.7.14 | solved | A one place trace shows the marks and the ray count before a long run; the 1 m files would have failed that check. | sim/lab/proof_scan_check.py
P10.7.16 | solved | Before a long run: run the mark check on a one place trace; it now reads every file kind. | sim/lab/proof_scan_check.py
| P10.7.20 | test | 40 villas of 4 sides at 9 minutes a side on the T4 take about 24 card hours, or 56 hours at 21 minutes a side as the slowest aimed scans took (calculated from measured times). Time one villa with the chosen setting. | docs/debate/NIGHT.md:280; sim/lab/otter_fix.py (docs/debate/agents/otter/fix_out.txt) |
P10.8.1 | solved | Three cores shared by all helpers; each of my runs used one core at low priority and stayed under 60 s. | docs/debate/agents/BRIEF.md
P10.8.3 | solved | Disk at 20:53 had 1.6 GB free of 469 GB (df). | docs/debate/agents/proof/paper.md
P10.8.8 | open | The repository holds one commit; a file lost or overwritten tonight cannot be brought back. | docs/handover/parts/history_before_2026-12-22.md
P10.9.1 | solved | Seen tonight: our 76 % uses a limit picked with the truth; the cure is Q8, freeze and test on new houses. | docs/debate/agents/crane/factory_limit.md
P10.9.3 | solved | Seen in me: my own summary said 1 mm roughness costs 0.35 dB; the calculation says 0.18 dB. | sim/lab/proof_numbers.py
P10.9.5 | solved | Seen here: 0.98 of walls shown sounds great until the 0.51 wrong beside it is read. | sim/lab/proof_controls.py
P10.9.10 | solved | Seen here: 76 % was quoted without saying the house has every inner wall first in line. | sim/lab/proof_q8_verdict.py
P10.9.20 | solved | Seen here: 'every scan file says which repairs it has' was ticked while 13 files carry no mark. | sim/lab/proof_scan_check.py
P10.10.1 | solved | Done in the combination round: my blueprint was written and sealed before I read any other. | docs/debate/blueprints/Badger.md
P10.10.2 | solved | Seal by sha256 posted before reading others (0dbb5191). | docs/debate/blueprints/Badger.md
P10.10.4 | open | Attack files open with the other side's idea at its strongest, then the one assumption; no author has confirmed that the wording is theirs. | docs/debate/agents/finch/audit.md
P10.10.5 | solved | Attacking Owl's assumption that a true wall is heard by both sides paid off: it is not. | sim/lab/proof_witness.py
P10.10.7 | solved | The deciding test was a 45 second laptop run, not a card run. | sim/lab/proof_witness.py
P10.10.8 | solved | Owl withdrew the two witness rule after the run. | /home/hex/ai-bridge/helpers.md
P10.10.9 | solved | Named: Beaver showed one through loss cannot count walls; I conceded and dropped it. | docs/debate/blueprints/Badger_v2.md
P10.10.14 | solved | The round allows two exchanges, then a test; my two were closed in one. | docs/debate/blueprints/ROUND.md
P11.1.6 | ruled out | Not for aiming: the picture cannot say who a mark is, and NIJ says it should not be the only reason for action. | https://www.ojp.gov/pdffiles1/nij/nlectc/245746.pdf
P11.1.11 | solved | NIJ: every operator needs practice with the device before use; plan a replay with known truth for that. | https://www.ojp.gov/pdffiles1/nij/nlectc/245746.pdf; quote: docs/debate/audit/sources_E.txt
P11.2.1 | open | NIJ names a hostage or standoff as a case where US police use such radar without a warrant; UAE practice not checked. | https://www.ojp.gov/pdffiles1/nij/nlectc/245746.pdf
P11.2.15 | open | In the US most states need a warrant for such radar unless there is an active emergency (NIJ); UAE rule not found. | https://www.ojp.gov/pdffiles1/nij/nlectc/245746.pdf
P11.2.20 | ruled out | Cannot certify an empty house: NIJ says sleeping, lying or shallow breathers may not be detected. | https://www.ojp.gov/pdffiles1/nij/nlectc/245746.pdf
P11.3.11 | open | 20 m: no live picture during entry: walls need a walk of about 15 m with the unit first, and hearing people needs the units still for minutes (a plan; no walk time measured or simulated). | docs/debate/agents/people/far.md
P11.4.1 | solved | The page already draws the house with the roof off, in 3D or from above (code and controls read). | app/villa.html
P11.4.5 | open | The page shows no north or street marker (searched the code for 'north'). | app/villa.html
P11.4.8 | solved | Unknown areas must be shown: metal blocks these radars, and NIJ tells users to treat such readings as unreliable. | https://www.ojp.gov/pdffiles1/nij/nlectc/245746.pdf
P11.4.17 | open | Xaver 1000 claims adult, child or animal; we have nothing that can say it. | https://camero-tech.com/wp-content/uploads/2022/06/Camero-Xave-1000.pdf
P11.5.2 | solved | No 'dB' appears as screen text in the page (searched). | app/villa.html
P11.6.1 | open | The likeliest deadly error: in our simulation lying people are found 3 times in 108 (team figure), and NIJ warns of the same. | https://www.ojp.gov/pdffiles1/nij/nlectc/245746.pdf
P11.6.11 | open | 20 m: not redone. From 20 m the far door rule failed its own test, so no door state is claimed (simulated). | Heron, chat 23:26; docs/debate/agents/mole/far_doors.md
P11.6.17 | solved | Metal and foil hide whole rooms; the screen must show 'not searched' there, never empty. | https://www.ojp.gov/pdffiles1/nij/nlectc/245746.pdf
P11.6.20 | solved | NIJ: it should not be the only reason for entry; the screen says so once, at the start. | https://www.ojp.gov/pdffiles1/nij/nlectc/245746.pdf
P11.8.3 | open | No police exemption or higher police limit found in TDRA V5.0 (searched the text). | https://tdra.gov.ae/-/media/About/regulations-and-ruling/EN/UWB-and-SRD-Regulations-50.ashx
P11.8.4 | hex | What does UAE law require before police scan a home with radar? I did not find or read it. | docs/debate/agents/proof/answer.md
P11.8.10 | open | The US Range-R is export controlled (search summary only, a lead); our own kit's export rules were not checked. | https://en.wikipedia.org/wiki/Range-R
P11.9.2 | solved | Analyser for first tests: LibreVNA, about USD 650 (team buy list, not rechecked). | docs/research/one-side/G_buy_list.md
P11.9.18 | solved | 20 m: step A about USD 1,645. Step B about USD 916 plus AED 805, plus a second computer not yet priced. The second unit about USD 816 plus one pole at AED 402. The analyser (EUR 1,050 and USD 65) only if the wall tests are unclear. Shipping and duties not all included. | docs/hardware.md
P11.9.19 | open | No Xaver 1000 price in the maker's brochure or the NIJ survey. | https://camero-tech.com/wp-content/uploads/2022/06/Camero-Xave-1000.pdf
P11.10.1 | solved | Xaver 100: about USD 9,000 in the 2012 NIJ survey. | https://www.ojp.gov/pdffiles1/nij/nlectc/240729.pdf
P11.10.2 | solved | Xaver 400: about USD 47,500 in the 2012 NIJ survey. | https://www.ojp.gov/pdffiles1/nij/nlectc/245746.pdf
P11.10.4 | solved | Range-R: USD 6,000 in 2012; the maker now sells a 2D version showing moving and still persons in range and bearing. | https://extantaerospace.com/products/through-wall-radar.html
P11.10.17 | solved | Stated limits: these radars cannot see through solid metal and may miss sleeping or lying people. | https://www.ojp.gov/pdffiles1/nij/nlectc/245746.pdf; quote: docs/debate/audit/sources_E.txt
P11.10.18 | solved | Prices opened: Range-R USD 6,000, Xaver 100 USD 9,000, Xaver 400 USD 47,500, all 2012. | https://www.ojp.gov/pdffiles1/nij/nlectc/245746.pdf; quote: docs/debate/audit/sources_E.txt
P11.10.19 | solved | US police use needs FCC certified units and a public safety radio licence (NIJ). | https://www.ojp.gov/pdffiles1/nij/nlectc/245746.pdf
P11.10.20 | open | What we aim at that the sheets don't claim: a two floor whole house map from outside. Not shown yet, and Camero claims room layouts. | https://camero-tech.com/wp-content/uploads/2022/06/Camero-Xave-1000.pdf
P11.11.1 | test | Show the page 10 s to an officer, ask him to draw the rooms and people from memory; count right rooms. | app/villa.html
P11.11.2 | test | After 10 s ask 'what do you do next?'; pass if the answer names the next scan or the door. | app/villa.html
P11.11.3 | test | Put one unsearched room on the picture; pass if the officer points at it and calls it unknown. | app/villa.html
P11.11.5 | test | Mix sure and likely marks; pass if 9 of 10 officers sort them right without being told the key. | app/villa.html
P11.11.9 | test | Show one wrong picture on purpose and see whether he still asks for a second look. | app/villa.html
P8.1.2 | open | not looked at | -
P8.1.4 | open | not looked at | -
P8.1.6 | open | not looked at | -
P8.1.9 | open | not looked at | -
P8.1.10 | open | not looked at | -
P8.1.11 | open | not looked at | -
P8.1.14 | open | not looked at | -
P8.1.15 | open | not looked at | -
P8.1.16 | open | not looked at | -
P8.1.19 | open | not looked at | -
P8.3.6 | open | not looked at | -
P8.3.9 | open | not looked at | -
P8.3.14 | open | not looked at | -
P8.3.16 | open | not looked at | -
P8.3.19 | open | not looked at | -
P8.3.20 | hardware | 20 m: a drone's body and blades near its antennas are not in the simulator and untested. Drones are left off the hardware list. | docs/hardware.md
P8.4.3 | open | not looked at | -
P8.4.4 | open | not looked at | -
P8.4.5 | open | not looked at | -
P8.4.8 | open | not looked at | -
P8.4.10 | open | not looked at | -
P8.4.11 | open | not looked at | -
P8.4.12 | open | not looked at | -
P8.4.13 | open | not looked at | -
P8.4.14 | open | not looked at | -
P8.4.15 | open | not looked at | -
P8.4.16 | open | not looked at | -
P8.4.18 | open | not looked at | -
P8.4.21 | open | not looked at | -
P8.4.22 | open | not looked at | -
P8.4.24 | open | not looked at | -
P8.4.28 | open | not looked at | -
P8.4.29 | open | not looked at | -
P8.4.30 | open | not looked at | -
P8.5.4 | open | not looked at | -
P8.5.5 | open | not looked at | -
P8.5.7 | open | not looked at | -
P8.5.8 | open | not looked at | -
P8.5.9 | open | not looked at | -
P8.5.10 | open | not looked at | -
P8.5.11 | open | not looked at | -
P8.5.12 | open | not looked at | -
P8.5.13 | open | not looked at | -
P8.5.14 | open | not looked at | -
P8.5.15 | open | not looked at | -
P8.5.16 | open | not looked at | -
P8.5.17 | open | not looked at | -
P8.5.18 | open | not looked at | -
P8.5.19 | open | not looked at | -
P8.5.20 | open | not looked at | -
P8.6.4 | open | not looked at | -
P8.6.5 | open | not looked at | -
P8.6.6 | open | not looked at | -
P8.6.7 | open | not looked at | -
P8.6.8 | solved | 20 m: garden walls in G501 to G504 are 1.96 to 2.64 m; from a 2.8 m pole they hide the house face below 1.9 to 2.6 m, so ground floor rooms are seen through the garden wall (calculated). | sim/lab/proof_numbers.py
P8.6.9 | solved | 20 m: in G501, G502 and G504 a neighbour stands 3.6 to 6.3 m beside or behind (G503 none), and in all four a house across the street 17 to 23 m from the face, so a 20 m spot is often inside another plot (simulated layouts). | sim/villa_hard.py
P8.6.10 | open | not looked at | -
P8.6.11 | open | not looked at | -
P8.6.12 | open | not looked at | -
P8.6.15 | open | not looked at | -
P8.6.16 | open | not looked at | -
P8.6.19 | open | not looked at | -
P8.6.20 | open | not looked at | -
P8.7.2 | open | not looked at | -
P8.7.4 | open | not looked at | -
P8.7.5 | open | not looked at | -
P8.7.8 | test | 20 m: calculated on the old trace. A person walking 4 to 12 m IN FRONT of the radar fills the picture (6 marks every run). A walker behind the radar needs the antenna's back side, which was not modelled. | docs/debate/agents/ant/movers.md (copied, not re-checked by me)
P8.7.9 | open | not looked at | -
P8.7.10 | test | 20 m: the phone and satellite bands in stress.py leave two gaps wide enough for the 320 MHz sway ruler, 2.69 to 3.3 and 3.8 to 4.8 GHz (calculated; the band list is assumed). Radar users there and real mast strength are not checked. | results/oneside/around/reality/stress.py
P8.7.12 | open | not looked at | -
P8.7.13 | open | not looked at | -
P8.7.14 | test | 20 m: calculated on the old trace. A dog is marked 5 times in 16 and 4 of those 5 pass the rhythm test, so rhythm does not reject it. The height and size gate the row asks about was not tried. | docs/debate/agents/ant/movers.md (copied, not re-checked by me)
P8.7.15 | open | not looked at | -
P8.7.16 | open | not looked at | -
P8.7.17 | open | not looked at | -
P8.7.18 | open | not looked at | -
P8.7.19 | open | not looked at | -
P8.7.20 | open | not looked at | -
P8.8.4 | open | not looked at | -
P8.8.5 | open | not looked at | -
P8.8.7 | open | not looked at | -
P8.8.11 | open | not looked at | -
P8.8.15 | open | not looked at | -
P8.9.3 | test | 20 m: at least two places. Geometry allows at most 21 to 46 % of inside wall length from the street and 43 to 81 % with one side added (calculated). Rule C draws less: on the unseen G503 front nothing true once the not-looked-at strips are left out (0.00 of 34.6 m, simulated). | docs/hardware.md, docs/debate/agents/crane/far_rules.md
P8.9.4 | open | not looked at | -
P8.9.5 | open | not looked at | -
P8.9.6 | open | not looked at | -
P8.9.7 | open | not looked at | -
P8.9.8 | open | not looked at | -
P8.9.10 | open | not looked at | -
P8.9.11 | open | not looked at | -
P8.9.12 | open | not looked at | -
P8.9.13 | open | not looked at | -
P8.9.14 | open | not looked at | -
P8.9.15 | open | not looked at | -
P8.9.16 | open | not looked at | -
P8.9.18 | open | not looked at | -
P8.9.19 | open | not looked at | -
P8.9.20 | open | not looked at | -
P8.10.4 | open | not looked at | -
P8.10.5 | open | not looked at | -
P8.10.7 | open | not looked at | -
P8.10.8 | open | not looked at | -
P8.10.9 | open | not looked at | -
P8.10.10 | open | not looked at | -
P8.10.11 | open | not looked at | -
P8.10.12 | open | not looked at | -
P8.10.16 | open | not looked at | -
P10.1.3 | open | not looked at | -
P10.1.4 | open | not looked at | -
P10.1.5 | open | not looked at | -
P10.1.6 | open | not looked at | -
P10.1.7 | open | not looked at | -
P10.1.8 | open | not looked at | -
P10.1.10 | open | 20 m: not settled by the movers run: the run does not test what this row asks. | docs/debate/agents/ant/movers.md (copied, not re-checked by me)
P10.1.12 | open | not looked at | -
P10.1.13 | open | not looked at | -
P10.1.15 | open | not looked at | -
P10.1.17 | open | not looked at | -
P10.1.18 | open | not looked at | -
P10.1.20 | solved | 20 m: a 4 m garden wall hides everything below 4.1 m from a 2.8 m pole; seeing 1 m up the face over it needs about 28 m of height, so ground rooms are reached only through the wall (calculated). | sim/lab/proof_numbers.py
P10.2.2 | open | not looked at | -
P10.2.3 | open | not looked at | -
P10.2.4 | open | not looked at | -
P10.2.7 | open | not looked at | -
P10.2.8 | open | not looked at | -
P10.2.11 | open | not looked at | -
P10.2.12 | open | not looked at | -
P10.2.13 | open | not looked at | -
P10.2.14 | open | not looked at | -
P10.2.16 | open | not looked at | -
P10.3.4 | open | not looked at | -
P10.3.5 | open | not looked at | -
P10.3.13 | open | 20 m: not settled by the movers run: the run does not test what this row asks. | docs/debate/agents/ant/movers.md (copied, not re-checked by me)
P10.3.14 | open | 20 m: not settled by the movers run: the run does not test what this row asks. | docs/debate/agents/ant/movers.md (copied, not re-checked by me)
P10.3.15 | open | 20 m: not settled by the movers run: the run does not test what this row asks. | docs/debate/agents/ant/movers.md (copied, not re-checked by me)
P10.3.16 | open | not looked at | -
P10.3.17 | open | not looked at | -
P10.3.18 | open | not looked at | -
P10.4.6 | open | not looked at | -
P10.4.8 | open | not looked at | -
P10.4.10 | open | not looked at | -
P10.4.11 | open | not looked at | -
P10.4.14 | open | not looked at | -
P10.4.15 | open | not looked at | -
P10.4.17 | open | not looked at | -
P10.4.19 | open | not looked at | -
P10.4.20 | open | not looked at | -
P10.5.4 | open | not looked at | -
P10.5.7 | solved | 20 m: theory allows about 4.7 cm in depth (3.2 GHz of band) and 8.4 cm sideways at 27 m after a 15 m walk (calculated: c over twice the band, and wavelength times range over twice the walk). | sim/lab/proof_numbers.py
P10.5.8 | open | not looked at | -
P10.5.9 | open | not looked at | -
P10.5.17 | test | 20 m: walls: about 15 s of walking a side. People: the simulated runs assume 8 minutes with two units; the found rate is being corrected for antenna gain and rays are not converged. | docs/debate/agents/people/far.md
P10.6.1 | open | not looked at | -
P10.6.2 | open | not looked at | -
P10.6.4 | open | not looked at | -
P10.6.5 | open | not looked at | -
P10.6.9 | open | not looked at | -
P10.6.12 | open | not looked at | -
P10.6.13 | open | not looked at | -
P10.6.16 | open | not looked at | -
P10.6.18 | open | not looked at | -
P10.7.1 | open | not looked at | -
P10.7.2 | open | not looked at | -
P10.7.3 | open | not looked at | -
P10.7.4 | open | not looked at | -
P10.7.5 | open | not looked at | -
P10.7.6 | open | not looked at | -
P10.7.7 | open | not looked at | -
P10.7.8 | open | not looked at | -
P10.7.9 | open | not looked at | -
P10.7.10 | open | not looked at | -
P10.7.11 | open | not looked at | -
P10.7.12 | open | not looked at | -
P10.7.15 | open | not looked at | -
P10.7.17 | open | not looked at | -
P10.7.18 | open | not looked at | -
P10.7.19 | open | not looked at | -
P10.8.2 | open | not looked at | -
P10.8.4 | open | not looked at | -
P10.8.5 | open | not looked at | -
P10.8.6 | open | not looked at | -
P10.8.7 | open | not looked at | -
P10.8.9 | open | not looked at | -
P10.8.10 | open | not looked at | -
P10.8.11 | open | not looked at | -
P10.8.12 | open | not looked at | -
P10.8.13 | open | not looked at | -
P10.8.14 | open | not looked at | -
P10.8.15 | open | not looked at | -
P10.8.16 | open | not looked at | -
P10.8.17 | open | not looked at | -
P10.8.18 | open | not looked at | -
P10.8.19 | open | not looked at | -
P10.8.20 | open | not looked at | -
P10.9.2 | open | not looked at | -
P10.9.4 | open | not looked at | -
P10.9.6 | open | not looked at | -
P10.9.7 | open | not looked at | -
P10.9.8 | open | not looked at | -
P10.9.9 | open | not looked at | -
P10.9.11 | open | not looked at | -
P10.9.12 | open | not looked at | -
P10.9.13 | open | not looked at | -
P10.9.14 | open | not looked at | -
P10.9.15 | open | not looked at | -
P10.9.16 | open | not looked at | -
P10.9.17 | open | not looked at | -
P10.9.18 | open | not looked at | -
P10.9.19 | open | not looked at | -
P10.10.3 | open | not looked at | -
P10.10.6 | open | not looked at | -
P10.10.10 | open | not looked at | -
P10.10.11 | open | not looked at | -
P10.10.12 | open | not looked at | -
P10.10.13 | open | not looked at | -
P10.10.15 | open | not looked at | -
P10.10.16 | open | not looked at | -
P10.10.17 | open | not looked at | -
P10.10.18 | open | not looked at | -
P10.10.19 | open | not looked at | -
P10.10.20 | open | not looked at | -
P11.1.1 | open | not looked at | -
P11.1.2 | open | not looked at | -
P11.1.3 | open | not looked at | -
P11.1.4 | open | not looked at | -
P11.1.5 | open | not looked at | -
P11.1.7 | open | 20 m: not settled by the movers run: needs a 30 minute tracking run. | docs/debate/agents/ant/movers.md (copied, not re-checked by me)
P11.1.8 | open | not looked at | -
P11.1.9 | open | not looked at | -
P11.1.10 | open | not looked at | -
P11.1.12 | open | not looked at | -
P11.1.13 | open | not looked at | -
P11.1.14 | open | not looked at | -
P11.1.15 | open | not looked at | -
P11.1.16 | open | not looked at | -
P11.1.17 | open | not looked at | -
P11.1.18 | open | not looked at | -
P11.1.19 | open | not looked at | -
P11.1.20 | open | not looked at | -
P11.2.2 | open | 20 m: not settled by the movers run: needs a 10 s answer; this run uses 120 s. | docs/debate/agents/ant/movers.md (copied, not re-checked by me)
P11.2.3 | open | not looked at | -
P11.2.4 | open | not looked at | -
P11.2.5 | open | not looked at | -
P11.2.6 | open | not looked at | -
P11.2.7 | open | not looked at | -
P11.2.8 | open | not looked at | -
P11.2.9 | open | not looked at | -
P11.2.10 | open | not looked at | -
P11.2.11 | open | not looked at | -
P11.2.12 | open | not looked at | -
P11.2.13 | open | not looked at | -
P11.2.14 | open | not looked at | -
P11.2.16 | open | not looked at | -
P11.2.17 | open | not looked at | -
P11.2.18 | open | not looked at | -
P11.2.19 | open | not looked at | -
P11.3.1 | open | not looked at | -
P11.3.2 | open | not looked at | -
P11.3.3 | open | not looked at | -
P11.3.4 | open | not looked at | -
P11.3.5 | test | 20 m: the first walk is the street side, about 15 m, 15 s at walking pace. A line 20 m outside the garden wall falls behind the house across the street in G501 to G504 (simulated layouts). | sim/villa_hard.py
P11.3.6 | open | not looked at | -
P11.3.7 | open | not looked at | -
P11.3.8 | open | 20 m: no. On G503 front rule C shows 0.18 of the walls and 0.73 of its lines are wrong, so no picture is good enough yet to act on (simulated). | docs/debate/agents/crane/far_rules.md
P11.3.9 | open | not looked at | -
P11.3.10 | open | not looked at | -
P11.3.12 | open | not looked at | -
P11.3.13 | open | not looked at | -
P11.3.14 | open | not looked at | -
P11.3.15 | test | 20 m: if one unit dies, what is left is untested: the street unit alone can see at most 21 to 46 % of inside wall length (calculated); the side unit alone has no figure. People then rest on one box, which needs the 112 dB leak test, not yet passed. | docs/hardware.md, docs/debate/agents/lynx/leak.md
P11.3.16 | open | not looked at | -
P11.3.17 | open | not looked at | -
P11.3.18 | open | not looked at | -
P11.3.19 | open | not looked at | -
P11.3.20 | open | not looked at | -
P11.4.2 | open | not looked at | -
P11.4.3 | open | not looked at | -
P11.4.4 | open | not looked at | -
P11.4.6 | open | not looked at | -
P11.4.7 | open | not looked at | -
P11.4.9 | open | not looked at | -
P11.4.10 | open | not looked at | -
P11.4.11 | open | not looked at | -
P11.4.12 | open | not looked at | -
P11.4.13 | open | not looked at | -
P11.4.14 | open | not looked at | -
P11.4.15 | open | not looked at | -
P11.4.16 | open | 20 m: not settled by the movers run: the run does not test what this row asks. | docs/debate/agents/ant/movers.md (copied, not re-checked by me)
P11.4.18 | open | not looked at | -
P11.4.19 | open | not looked at | -
P11.4.20 | open | not looked at | -
P11.5.1 | open | not looked at | -
P11.5.3 | open | not looked at | -
P11.5.4 | open | not looked at | -
P11.5.5 | open | not looked at | -
P11.5.6 | open | not looked at | -
P11.5.7 | open | not looked at | -
P11.5.8 | open | not looked at | -
P11.5.9 | open | not looked at | -
P11.5.10 | open | not looked at | -
P11.5.11 | open | not looked at | -
P11.5.12 | open | not looked at | -
P11.5.13 | open | not looked at | -
P11.5.14 | open | not looked at | -
P11.5.15 | open | not looked at | -
P11.5.16 | open | not looked at | -
P11.5.17 | open | not looked at | -
P11.5.18 | open | not looked at | -
P11.5.19 | open | not looked at | -
P11.5.20 | open | not looked at | -
P11.6.2 | open | not looked at | -
P11.6.3 | solved | 20 m: the wave is slower in block. Uncorrected, a thing behind the outer wall is drawn about 22 cm too deep, behind one inner wall 36 cm, behind two 50 cm. The drawing takes off 15 cm, leaving 7, 21 and 35 cm (calculated). That can put a person in the next room. | docs/debate/agents/ant/wall_delay.md
P11.6.4 | open | not looked at | -
P11.6.5 | open | not looked at | -
P11.6.6 | open | not looked at | -
P11.6.7 | open | not looked at | -
P11.6.10 | open | not looked at | -
P11.6.12 | open | not looked at | -
P11.6.13 | open | not looked at | -
P11.6.14 | open | not looked at | -
P11.6.15 | open | not looked at | -
P11.6.16 | open | not looked at | -
P11.6.18 | open | not looked at | -
P11.6.19 | open | not looked at | -
P11.7.1 | open | not looked at | -
P11.7.2 | open | not looked at | -
P11.7.3 | open | not looked at | -
P11.7.4 | open | not looked at | -
P11.7.5 | open | not looked at | -
P11.7.6 | open | not looked at | -
P11.7.7 | open | not looked at | -
P11.7.8 | open | not looked at | -
P11.7.9 | open | not looked at | -
P11.7.10 | open | not looked at | -
P11.7.11 | open | not looked at | -
P11.7.12 | open | not looked at | -
P11.7.13 | open | not looked at | -
P11.7.14 | open | not looked at | -
P11.7.15 | open | not looked at | -
P11.7.16 | open | not looked at | -
P11.7.17 | open | not looked at | -
P11.7.18 | open | not looked at | -
P11.7.19 | open | not looked at | -
P11.7.20 | open | not looked at | -
P11.8.5 | open | not looked at | -
P11.8.6 | test | 20 m: the antenna beam, about 35 degrees, is 14 m wide at 22 m, so it lights neighbours 4 to 6 m beside the house; the picture must blank everything outside the plot (calculated). | sim/lab/proof_numbers.py
P11.8.7 | open | not looked at | -
P11.8.8 | open | not looked at | -
P11.8.9 | open | not looked at | -
P11.8.11 | open | not looked at | -
P11.8.12 | open | not looked at | -
P11.8.13 | open | not looked at | -
P11.8.15 | solved | 20 m: 25 mW gives 0.04 V/m at 20 m and a 100 mW permit level 0.09 V/m, over 30 times under the 3 V/m medical devices are tested to (IEC 60601-1-2; calculated). | sim/lab/proof_numbers.py, https://www.tuvsud.com/en-gb/resource-centre/blogs/uk/testing-and-certification-blog/radiated-rf-immunity-testing-for-medical-devices
P11.8.16 | open | not looked at | -
P11.8.17 | open | not looked at | -
P11.8.18 | open | not looked at | -
P11.8.19 | open | not looked at | -
P11.8.20 | open | not looked at | -
P11.9.1 | solved | 20 m: no radar chip was chosen: two software radios (bladeRF) at 1.6 to 4.8 GHz. That 24 to 77 GHz kits do not pass block is our reading, with no number or source. | docs/hardware.md, docs/debate/agents/lynx/radio.md
P11.9.3 | open | not looked at | -
P11.9.4 | test | 20 m: no cable between the two units; each radio takes the sender's direct signal as its time and phase reference (calculated, untested). | docs/debate/agents/lynx/split.md
P11.9.5 | open | not looked at | -
P11.9.6 | open | not looked at | -
P11.9.7 | hardware | 20 m: the pole must hold under 0.5 to 1 mm of sideways sway or be measured in two directions (made-up data); the listed light stand is untested in wind. | docs/debate/agents/bat/radio_demand.md
P11.9.8 | test | 20 m: drones only for walls, later. Correcting drone shake from the echoes alone fails from 2 mm (older method, simulated). Bat's three-ruler method found breathing with 4 cm of shake, on made-up data only and 16 runs. | docs/handover/parts/people.md, docs/debate/agents/bat/shake_method.md
P11.9.9 | open | not looked at | -
P11.9.10 | open | not looked at | -
P11.9.11 | open | not looked at | -
P11.9.12 | open | not looked at | -
P11.9.13 | open | not looked at | -
P11.9.14 | test | 20 m: no clock cable: the direct path between the two boxes is the reference and must be above -81 dBm for 30 s. Calculated: -66 to -78 dBm at 5 to 20 m apart passes; the corner plot layout reads -82 dBm, 1 dB short (noise figure 8 dB). | docs/debate/agents/lynx/split.md
P11.9.15 | open | not looked at | -
P11.9.16 | open | not looked at | -
P11.9.17 | solved | 20 m: per unit: radio 0.36 kg, three antennas 0.6 kg, position parts 0.18 kg, pole 2.15 kg, so about 3.3 kg plus laptop, cables and pads (makers' figures; laptop not weighed). | docs/hardware.md
P11.9.20 | open | not looked at | -
P11.10.5 | open | not looked at | -
P11.10.6 | open | not looked at | -
P11.10.7 | open | not looked at | -
P11.10.8 | open | not looked at | -
P11.10.9 | open | not looked at | -
P11.10.10 | open | not looked at | -
P11.10.11 | open | not looked at | -
P11.10.12 | open | not looked at | -
P11.10.13 | open | not looked at | -
P11.10.14 | open | not looked at | -
P11.10.15 | open | not looked at | -
P11.10.16 | open | not looked at | -
P11.11.4 | open | not looked at | -
P11.11.6 | open | not looked at | -
P11.11.7 | open | not looked at | -
P11.11.8 | open | not looked at | -
P11.11.10 | open | not looked at | -
P11.11.11 | open | not looked at | -
P11.11.12 | open | not looked at | -
P11.11.13 | open | not looked at | -
P11.11.14 | open | not looked at | -
P11.11.15 | open | not looked at | -
P11.11.16 | open | not looked at | -
P11.11.17 | open | not looked at | -
P11.11.18 | open | not looked at | -
P11.11.19 | open | not looked at | -
P11.11.20 | open | not looked at | -
