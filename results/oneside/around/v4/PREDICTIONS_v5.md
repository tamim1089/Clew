# Version 5 of the ground floor wall rule (simulated). Written 2026-12-22 06:54:41, before any score of G301 to G306 was made
Frozen: sim/lab/lines4b.py e40f8511ff011c00, sim/lab/lines4b_run.py 066c75c26ef24d15; settings and background as version 4 (settings.json 0773343817e5e88c, background4.npz 62a2fe5c6c41e4f6).
Two changes against version 4, both prompted by misses in the test villas G50 and G52, so G47 to G54 cannot test version 5:
- src 1.5: walls from 1.5 m on can be the source of a plot wall copy (was 2.3 m).
- dense: where two lines stand closer than 0.9 m, the one with more evidence per step stays (was more evidence in all). The gap rule already touched only the shared part; in G50 one long line ran through two real walls that stand end to end.
Practice, 26 villas: 0.915 shown, 15.8 of 865 m wrong (version 4: 0.913, 15.9 of 864). The first change adds the 0.002, the second changes nothing there. So practice does not show that version 5 is better, only that it does no harm.
Test: G301 to G306, once each, next to versions 3 and 4 on the same scans. These villas have walls close to the outer walls, which our practice villas mostly do not, so both versions should do worse than on G47 to G54.
Predictions: 1. version 5 shows at least as much as version 4 less 0.02 on average. 2. version 5 draws no more wrong metres than version 4. 3. version 4 and version 5 show 0.55 to 0.90. 4. wrong wall of version 5 under 0.12 of the drawn metres.

## Results (simulated), written 2026-12-22 07:19:01: only G301 and G302, G303 to G306 were not tested
G301: version 3 with tidy 0.93 shown, 1.7 m wrong; versions 4 and 5 both 0.98, 1.8 m. G302 (2.0 dB damp): 0.64, 1.6 m; versions 4 and 5 both 0.64, 15.6 m.
Version 5 scores the same as version 4 on both, so this test says nothing about its two fixes.
Predictions on two villas: 1 held, 2 held (equal), 3 held (0.81), 4 BROKEN (0.175 wrong). Not adopted.
