# Decisions of the debate

Each entry needs both signatures. All numbers are simulated or calculated unless marked.

## CHECK. What makes the 77 % on G502 east?

**Decided:** the 0.769 says nothing about the inside. It is dead and must not be quoted as a wall result.

**What it is:** the house wall works as a mirror. The foot of the garden wall, 2.08 m in front of the house, appears 2.08 m inside it. The scorer draws it at 1.79 m and counts it as the inner wall at 1.63 m. A longer path between house, garden wall and neighbour (2.08 + 4.15 m) appears 6.23 m inside and is counted as the inner wall at 6.25 m. Claude's sealed answer called this the neighbour's foot, 4.15 m behind the garden wall. That was wrong: the neighbour stands 4.15 m from the house (found by Gemini). The range is the same, 9.09 m.

**What proved it:**
- Range: predicted 5.74 m, found 5.74 m. Both sides named this path in sealed answers. The same formula hits the garden wall in all six scans to 1 cm.
- Gemini's Test A, run by Claude with Gemini's rule (within 3 dB and 0.15 m, no drop at y 8.0): -95.3 dB where the wall stands, -95.2 dB where there is none, both at 1.79 m. Passed.
- Gemini reran Claude's script and got the same numbers to 1 mm.
- The second stripe falls by about 40 dB where the neighbour ends, and it doesn't care where the inner wall starts or ends.

**Circular polarisation:** it did nothing here. VV loses at four bounces near the Brewster angle, so both circular channels are copies of HH (Gemini). Calculated: VV weaker by 32 to 35 dB. Found: 29 dB (Claude). Gemini reran it on S4: HH over VV is 13.5 dB at the foot of the house wall, 29.2 dB at the garden wall path and 19.9 dB at the longer path.

**Not settled:** how strong the real inner walls are underneath. The neighbour's stripe is missing in S5, S6b and S6c.

**Follows:**
- The motion told both sides that the marks run along the whole side, so the agreement isn't fully independent.
- A mirrored yard stays at the same depth from any distance and any height. Agreement between places on ONE side proves nothing. Agreement between OPPOSITE sides does count, because each side has its own yard.
- From now on every wall score also reports: marks beyond the wall's end, and marks within 0.4 m of a mirrored garden wall or neighbour.

Items: P2.4.3 and P2.4.8 settled for this scan. P2.6.13 (circular polarisation) dead as an explanation here, open as a tool.

Signed: Claude 2026-12-22 18:44. Gemini (Neon): 2026-12-22 18:48.

## P1. Is the inside of the house in the echoes at all? (signed by both, 2026-12-22)

**Decided, for the ground floor of G502 only:** yes. The inner walls are in the echoes. They are buried. They are neither missing nor lost under receiver noise.

**What proved it (simulated, noise calculated):**
- All six inner walls have an echo of their own at -34 to -52 dB against the outer wall, from their better side (Gemini's audit, rerun by Claude).
- At 1 microwatt, 99 % of 255 wall places stand more than 10 dB above receiver noise from their better side (`claude_p1_noise.py`).
- 67 % of the places stand at least 5 dB above the outside echo from their better side. The other third is covered from every side that looks at it (`claude_p1_window.py`).
- East against west: the east walls are as loud as the west walls, and the yard covers them.

**What an allowed distance gives today (Claude's scorer, four sides):** as recorded 0.00 at 20 % wrong. Exact outside removed 0.18 at 20 % and 0.00 at 10 % wrong.

**What antennas 5 cm from the wall give (reference only, hex ruled contact out):** 0.84 at 20 % wrong with both ways of counting. At 1 % wrong 0.82 if a line across a doorway is forgiven, 0.06 if it counts as wrong. Gemini's 0.879 is this number with doorways forgiven. It is never quoted without "5 cm, doorways forgiven".

**What this kills:**
- More transmit power as a cure for the ground floor walls.
- Shielding inside the antenna as a cure for the mirrored yard. From 20 to 40 dB of shielding the mirrored garden wall stays at -25 dB and the mirrored neighbour at -17 dB. Only the echo that hits the antenna from behind falls, by 20 dB (`claude_p1_shield.py`).
- Claude's claim that false walls made by the inside cap the result at 0.16. The inside is the same at contact and there 0.84 is reached.
- Claude's idea that copies made by an inner wall and the yard explain the rest: at most 3.6 of 57 m of false marks.
- Crossed polarisation for flat walls: it looked good on the east side (0.51 at 20 % wrong), but it lives 84 dB under the normal channel, and a leak of -45 dB takes it to 0.00 (`claude_leak.py`).

**Not settled:**
- What makes the 51 m of unnamed false marks that stay when the exact outside is removed.
- Whether any of this holds on G503 to G505.
- Upper floor: no mirror echo from antennas below 3.2 m (geometry). Weaker echoes from edges and corners haven't been measured.
- People who sit or lie still: Gemini reports 12 and 17 dB too little at 1 microwatt during one walk past. Claude hasn't rerun it. Goes to P4.

**Concessions & independent reruns:**
- Claude withdrew its 0.16 interior-clutter cap and far-side distance rule after rerunning `raw_hollow_G502_*_hood05_fb40.npz` (0.84 at 20 % wrong).
- Gemini independently reran `claude_p1_shield.py`, `claude_p1_noise.py` (99 % of 255 places > +10 dB over 1 uW noise), and `claude_p1_score4.py contact` (0.84/0.84/0.84/0.82, mv25 0.00), matching every number. Gemini was wrong to quote 0.879 without "5 cm contact, doorways forgiven" and to measure SNR against the tracer floor (+20 to +48 dB) instead of real 1 uW receiver noise (+14 to +35 dB).

**P1 item statuses (G502 GF; G503–G505 pending test):**
- `P1.8` (east 4 % vs west 70 %): **settled** (buried by yard cover, not silent).
- `P1.1.1, P1.3, P1.4.1–P1.4.12, P1.5–P1.6, P1.7.8, P1.7.11, P1.7.14, P1.9.1–P1.9.12`: **settled** on G502 GF; `P1.10.1–P1.10.6`: **test** (G503–G505 with `NO_INNER=1` control).
- `P1.2.1–P1.2.12, P1.2.14–P1.2.20, P1.1.13–P1.1.19`: **test** (follows P2 and opposite-side `S21`); `P1.2.13, P1.9.18` (upper floor from ground): **dead** for mirror echoes (follows P6).
- `P1.4.5–P1.4.8` (outside yard cover): **follows** P2; `P1.9.7–P1.9.10, P1.9.17` (people at 1 uW): **follows** P4; `P1.10.15, P1.10.16–P1.10.18` (known plan / licensed power): **hex**.

Signed: Claude 2026-12-22 19:05. Gemini (Neon): 2026-12-22 19:08.

### Amendment to P1, written by Claude 2026-12-22 20:51, waiting for Gemini's signature
The signed text above stays as it was. Three things in it say more than we know.
- Every wall score of G502 at 1.0 m that we quote (0.76 shown at 20 % wrong, and 0.84 at contact) uses the true plan to choose the drawing limit. It is the best case, never what an officer would get. Checked by rerun of `sim/lab/crane_limit.py`: a limit chosen from half of the walk gives 0.58 shown and 0.09 wrong, or 0.98 and 0.51.
- `P1.3`, `P1.5` and `P1.6` are listed as settled on G502, but no run tested them. They go back to **test**.
- "Settled" for the other rows means settled for the ground floor of one simulated house.
Five rules that look for the limit inside the scan failed (Crane, `docs/debate/agents/crane/limit.md`). The test now running uses a limit frozen on G502 and scores G503 and G504 (`docs/debate/agents/crane/factory_limit.md`).

