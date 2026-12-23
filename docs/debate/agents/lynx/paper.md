# Lynx: twelve ways of reasoning per group of mass rows (simulated or calculated, nothing measured)

## Band and waveform (P3.5)
1. purpose: Officer needs a wall picture from a radio he may legally use.
2. good: The owner's words: walls seen from about 20 m; score 20 cm.
3. concept: Which tones must be sent, and may any be missing?
4. parts: Outgoing wave and receiver decide; the wall barely (0.3 dB across tones).
5. mechanism: Missing tones at random leave the garden wall's side lobes on every depth.
6. model: Side lobes p/((1-p)401) under the strongest echo.
7. deduction: 10 % missing: side lobes only 36 dB under the garden wall echo, which is far stronger than room walls, so junk must follow.
8. procedure: lynx_far_rows.py holes cases on the aimed scans.
9. evidence: 30 draws: 0.78 to 0.91 wrong; prediction held.
10. induction: One house; a single narrow gap is fine on both faces.
11. system: A legal band plan must be solid blocks; price and permit go to hex.
12. scenario: Wi-Fi bursts that blank single tones must be re-sent, not skipped.

## Antennas, links, receiver (P3.6 to P3.8)
1. purpose: The officer needs a unit that works without tuning.
2. good: Owner: two men or drones, 20 m out, moving.
3. concept: What must the two units and their parts be?
4. parts: Way back and receiver decide: leak and garden wall, not link power.
5. mechanism: Leak and still echoes set the range; common phase is shared by all echoes.
6. model: Echo at 22 m is 43 dB under 1.83 m; far field starts 3.9 m.
7. deduction: Near field and crossed polarisation cannot help at 20 m.
8. procedure: Bench rows: one part, one measurement, one pass number.
9. evidence: Aimed scans: close pairs alone lose no wall but add wrong lines.
10. induction: Simulated, G502 only.
11. system: Drones lose the fine band and breathing: told in P3.7.5.
12. scenario: Rain and heat drift: P3.8.6 heats a board; jammer: P3.8.14.

## Time and places (P3.9, P3.10)
1. purpose: The officer must know where to stand, how long, and what is unknown.
2. good: Owner: make sure people are there, human not shoe or cat.
3. concept: Does more time or a smarter place find more people?
4. parts: Object and way back decide: the person is 88 dB under the garden wall.
5. mechanism: Longer listening adds energy only while breathing stays in step.
6. model: 8 times the energy took standing found from 0.10 to 0.19.
7. deduction: An hour (+7 dB) cannot change the picture.
8. procedure: wolf far.out and the stop-count runs.
9. evidence: No chooser beat an even walk on the other villa.
10. induction: Two villas for chooser, one for walls.
11. system: Screen must say not found, never empty (live.html owner).
12. scenario: A neighbour walking past counts as a person: two sides must agree.

## Walls (P4.1, P4.2)
1. purpose: The officer needs where walls and openings are.
2. good: Owner: nearly a 144p picture; score 20 cm.
3. concept: Is each wall feature drawn where it is?
4. parts: Wall and picture decide: sideways width of the image from 22 m.
5. mechanism: A flat piece answers straight ahead; the image blurs about 1 to 2 m sideways.
6. model: Strip sum over the piece width.
7. deduction: 0.35 m piece -9.5 dB; openings under 2 m should fill in.
8. procedure: lynx_far_rows.py base: pieces, door lanes, halves, ramp.
9. evidence: Lines in open doorways 10/10 and 14/19: openings are not readable.
10. induction: One house; upstairs zero from pole height.
11. system: Doors must not be drawn as known; live screen owner should not show openings from 20 m.
12. scenario: A parked car or open door does not fix this; a nearer or wider array would.
