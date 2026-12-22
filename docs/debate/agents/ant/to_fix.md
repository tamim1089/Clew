# Ant: rows a second reader called weaker or wrong (written by Claude, 2026-12-22 21:04)

Fix the wording so that it says what the source shows and nothing more, or put the row back to test. Then ask the reader named in check.md to look again.

- P7.9.9 (wrong): DECISIONS.md P1 gives 0.00 and 0.18 for the old antenna distances on four sides, not for 1 m. Drop "at 1 m".
- P7.10.12 (weaker): First place once is in the output. "Nothing was tuned on them" is not shown there; say "practice villas".
- P7.10.15 (weaker): A judgement about how to report, not a result. The ranks it uses are right.
- P7.10.19 (weaker): The stored output shows 0.13 to 0.38 s, not up to 0.60 s.
- P8.1.17 (weaker): Reasoning only, TEAM.md tests nothing. Say "should not appear in a tone receiver (not tested)".
- P8.2.19 (wrong): scan_check.py does test the marks, short_bounces included (made(), lines 20 to 35). One script covers both.
- P8.3.1 (weaker): numbers match the table; say calculated (one_tone_error.py).
- P8.3.2 (weaker): numbers match; say simulated, checked against sim/lab/fdtd2.c, two sender places and one door width.
- P8.3.3 (weaker): say simulated; a stand-in at 200,000 rays, fault not repaired: test.
- P8.3.4 (weaker): say simulated (fdtd2.c); free edges not repaired, so it names a fault: test.
- P8.3.10 (weaker): 0.9 to 2.8 dB is the bare grid alone. In concrete the added loss is about 2 dB once through, 4 dB there and back.
- P8.4.17 (weaker): Reran: 1.5 to 3.2 dB. Shakya's table says 1 cm clear glass, the text says 0.5 cm; give both.
- P8.6.17 (weaker): 0.0003 is at 1 % wrong. Drawing 15 % of the metres shows 5.7 % of walls, and a typical plan gets up to 5.4 m (P7.9.12).
