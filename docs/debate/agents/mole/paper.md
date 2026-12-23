
## Lines and inference (P4.11.10, .15, .16, .17), 2026-12-23
1. Purpose: the officer must know which drawn line to trust.
2. Good: "Live picture; stale parts red" (owner). No pass mark set by me.
3. Concept: does any drawn line come from a rule instead of an echo?
4. Parts: only the picture step decides.
5. Mechanism: a mark is a peak in one lane; the line rule keeps peaks that run 0.8 m or more.
6. Model: rule C marks are a subset of all peaks above -32 dB.
7. Deduction: the rules can delete marks, never add one.
8. Procedure: swap the line rule for plain peaks, same scorer (sim/lab/mole_lines_off.py).
9. Evidence: rules off 0.38/0.43 shown, 0.30/0.20 wrong; on 0.35/0.30, 0.21/0.23. Walls moved 1 m: 0.00.
10. Induction: one house, two sides.
11. System: a page needs no "filled by rule" mark.
12. Scenario: a parked car adds peaks; not tried.

## Doors and furniture without a scan of their own
1. Purpose: where an officer can go through, and what stands in the way.
2. Good: the owner's words; no mark as sure unless tested.
3. Concept: does a thing's echo differ from blank wall at 20 m?
4. Parts: wall, object, way back decide.
5. Mechanism: a flat face answers only the antenna at its own height and angle.
6. Model: flat-face sum (mole_far_rows.py), no clutter.
7. Deduction: low things need low rows.
8. Procedure: base, doors_open, no_furn scans (want_mole.txt).
9. Evidence: waits for the card.
10. Induction: G502 only so far.
11. System: door results feed the path and people rows.
12. Scenario: a parked car or a metal gate in front breaks the low rows.
