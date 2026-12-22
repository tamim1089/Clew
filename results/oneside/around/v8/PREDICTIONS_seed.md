# Rule or rays: G503 back scanned twice, SEED 42 and 43. Prediction
Written 2026-12-22 10:10:44, before any new scan of G503 or G502 was home here. Simulated. Code: sim/lab/lines4_echo_seed.py 3cda136ed74d243c, job tools/colab/walls_seed43.sh 3ad6d771555ab917.
Rule frozen, cleaned, without band features, learned on G502 only. Places whose nearer side is the back.
Error of one look = half the power of the difference against the echo, all depths of the band together:
  outer wall -35 dB (-50 to -25); 1 to 4 m -20 dB (-28 to -14); 4 to 10 m -12 dB (-16 to -8).
Level input at true places, difference between the looks: under 4 m 0.8 dB (0.3 to 2), 4 m and deeper 2 dB (1 to 4).
Missed = the chance is not above that of 95 % of the empty places. Of the places look 1 misses, look 2 finds 0.15 (0.03 to 0.35). So I expect most misses to belong to the rule or to hidden walls, not to the rays.
Fixed in advance: 0.5 or more found by look 2 = rays are the main cause; 0.2 or less = not the rays; between = both. Under 20 missed places = no verdict.
Limits: one side of one villa, one villa to learn from. Missed by both looks can also mean that both looks lack the same echo (a fault of the simulator that does not depend on the seed).

Note 2026-12-22 10:13:36, still no new scan home: job file changed (asks for s_fix = 1 in both looks), new sha256 starts 44c7bfbf55352c06. Predictions unchanged.

Note 2026-12-22 10:18:25, seed job not sent yet: it now goes through the lock for tests on the card, sha256 starts 7cb5024915021ad3. sim/walk.py and sim/walk_hollow.py on Colab changed at about 10:19 (lead: a scan waits and repeats a step when the card is full, same seed gives the same numbers), so their checksums may differ from the code of the first look. Predictions unchanged.

## Added 2026-12-22 10:35:03, no scan with the new edge form home yet
Third repair of the edges (sim/edge_mix.py, edge_mix = 2); scans restart at about 10:35. Seed job and starter ask for it. sha256 now: job 6d8f37a2658f5c71, comparison 3559cf094f6ba343 (only a list of places added). Seed predictions unchanged.

New comparison, never a score: G503 back, west and east in the new form against the old form (data/old_sheet_edges), sim/lab/lines4_echo_forms.sh. Same frozen rule, learned on the new G502, same way of counting. Both forms have seed 42, so most of the ray error is the same in both.
Prediction, share of true places whose verdict changes (found in one form only, both directions together): under 4 m 0.05 (0 to 0.15), 4 m and deeper 0.15 (0.05 to 0.35). Difference of the whole signal against the echo, 4 to 10 m: -10 dB (-16 to -4), 1 to 4 m: -20 dB (-28 to -12). (The program prints half the power, that is 3 dB less.)
The result changes nothing in the frozen rule.

Note 2026-12-22 10:43:45, no new scan home: starter, seed chain and seed job ask for joints = 1 and rim_pairs = 1 too. Job sha256 starts 9d1c61c0cc79949b. The comparison with the old-form G503 now shows all three edge repairs together (edge_mix, joints, rim_pairs); its prediction was written for edge_mix alone and is left as it is.

## Second prediction for old against new form on G503, added 2026-12-22 10:46:45, no new scan home
For all three edge repairs together (edge_mix, joints, rim_pairs). The first one, for edge_mix alone, stays above as it was. I knew from the lead: behind one window of G501 the last repair changes the echo at 0.5 to 2 m deep by nearly its own strength, at plain wall much less.
Share of true places whose verdict changes, both directions together: under 4 m 0.12 (0.03 to 0.30), 4 m and deeper 0.20 (0.07 to 0.40).
Difference of the whole signal against the echo: 1 to 4 m -12 dB (-20 to -5), 4 to 10 m -8 dB (-14 to -3). (The program prints 3 dB less.)
The program does not split places by window, so "more change near windows" is not tested by it.

Note 2026-12-22 10:55:57, no new scan home: one more edge repair is coming (delay and loss per tone in the edge echo of block walls). The comparison with the old form now shows all edge repairs together. The 10:46 prediction stays as it is and was written without this repair.

Note 2026-12-22 11:19:26, new scans home: 0. Scans restarted at 11:18:01 with all edge repairs. Starter and seed job ask for edge_tones = 1 and hollow_rims = 1 too (the second look has hollow_rims = 0, because it is traced without the hollow copy). The seed job goes out when G503 back is home, not after all four sides. Job sha256 starts ecdba143323d85f2. Predictions unchanged.
2026-12-22 11:20:03 Seed job no longer holds the test lock while it waits for memory (lead): waits for 6 GB free, takes the lock only if free at once, checks memory again. Tried here with a dummy card, four cases. Job sha256 starts a0946d23decbec91.

Note 2026-12-22 11:41:24: starter and seed job ask for short_bounces = 1 too. Job sha256 starts b2886a0cd05abc7b. The seed job was sent at 11:31 on a void scan and stopped at 11:40 while it still waited for the card; it traced nothing. The comparison with the old form now also contains the corner repair, label: all simulator repairs since 10:36 together. Both predictions for it were written without that repair and stay as they are.
