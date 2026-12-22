# DOORS and FEATURES card sheets (Mole), written 23:57, before any run. Not to be run before the scan check passes.

## DOORS (sim/lab/mole_doors_card.py, at most 25 card minutes, 3 traces)
- G502 east, row 1.2 m only: the pole rows read the lintel; 1.2 m has the largest calculated open to shut gap (15 against 3 dB); drone rows see only upstairs.
- Six doorways, walls 1.6, 3.7 and 6.2 m behind the face, a different state in each run. Wall lines given from the plan: only the door call is tested.
- Rule: mole_far_door.py 5020f004f1c14179, unchanged. It was set on two rows; here it gets one.
- Changes from the group line: no 45 degree leaf (the scene builder makes boxes only), no pocket or corner door. Sliding half, glass, steel, double, 90 degrees and a 10 cm gap are in.
- Senders every 0.8 m, receivers within 0.85 m (half the senders of the earlier far scans), so the card limit holds.
- PREDICTION: fails. With 73 % shut it scores 0.55 (0.2 to 0.75), under the 0.73 of always saying shut. Open told right 2 of 8 or fewer. Open reads 3 dB or more under shut on 4 of 6 doorways (chance 50 %). Chance it beats 0.73: 10 %.
- Kill: does not beat 0.73, or fewer than 3 of 6 doorways show 3 dB between open and shut.

## FEATURES (sim/lab/mole_feat_card.py, at most 35 card minutes, 4 traces: bare and full twin, rows 1.2 and 2.8 m)
- Column, 6 stair steps, shaft with a pipe, two pipes, gypsum partition, beam, socket plate, balcony. No niche, courtyard, garage, porch or roof room.
- PREDICTION: change of 3 dB or more at the spot: column, shaft, stair, pipes yes (in at least one row), gypsum yes, beam only in the 2.8 m row, socket no. Drawn over the limit: 3 of 7 (column, shaft, stair). Walls behind change by more than 0.05 (chance 60 %), so the tick "walls within 0.05" fails.
- Kill for a feature: under 3 dB change at its spot in both rows.

## Files and lane lines
Files for the card: sim/lab/mole_card_lib.py (ee93c014), mole_doors_card.py (1624e020), mole_feat_card.py (e3853103), mole_far_door.py (5020f004), plus today's neon_hood_test.py, walk_hollow.py, aim_rays.py, fast_sum.py, rim_pairs.py. The other imports are in git at 44a7147.
    mole_doors | 25 | /content/clew | AIM=0.9 EVEN=1 UNION=2 python3 -u sim/lab/mole_doors_card.py
    mole_features | 35 | /content/clew | AIM=0.9 EVEN=1 UNION=2 python3 -u sim/lab/mole_feat_card.py
Laptop checks done: all 7 scenes build; both scorers run on a stored scan (no trace). Card minutes are an estimate (26 s a sender from the union check).
