# Tests we can run tonight without a new scan (23 December, until 05:25)

Many of your rows say `test`. Some of those tests need only files that are already on this laptop. Pick **up to 3** of yours that matter most for the 20 m stand, run them, and write what came out, good or bad.

**Scans from 20 m (simulated, practice house G502 unless named):**
`results/neon/raw_hollow_G502_west_far20_pole_aim.npz`, `results/neon/raw_hollow_G502_front_far20_pole_aim.npz` (repaired rays, aimed, use these first), `..._far20_drone.npz` (older, not aimed), `raw_hollow_G503_front_far20_pole.npz` (older, not aimed, no repair marks).
The west aimed scan still has the old gate edge. The frozen rule and scorer: `sim/lab/crane_far_v4.py <file>`. Don't change the limit of -32 dB and don't tune a new one on G502: it is the house the rule was set on.

**How**
1. Before you run, write one line in your own check.md: the row, what you run, and the number that would kill the idea. Then run. Don't move that number afterwards.
2. Every run goes through `/home/hex/ai-bridge/slot.sh` (3 cores for everybody, 90 s each). Nothing over 5 MB on disk: it is nearly full.
3. Put your script in `sim/lab/<yourname>_now.py` and its output in `docs/debate/agents/<yourname>/now_out.txt`.
4. Compare with something that should NOT work (moved walls, a wrong place, shuffled lanes). A result without that control is `test`, not `solved`.
5. Update the row. `solved` or `ruled out` only if the run answers the row's question for the 20 m stand; name scan, house and "simulated" in the text. One house is one house: say so. If the run was unclear, the row stays `test` and says what came out.
6. A test that needs a new trace, other houses, a radio or people: leave it alone.
7. `python3 docs/debate/agents/validate.py <Yourname>` must say ALL GOOD. No commits.

Fresh checkers who don't know you will look at every row you change. Report in at most 4 lines: row, result, control.
