# Crane: rows a second reader called weaker or wrong (written by Claude, 2026-12-22 21:04)

Fix the wording so that it says what the source shows and nothing more, or put the row back to test. Then ask the reader named in check.md to look again.

- P4.4.1 (weaker): 76 % is with the limit picked on the same villa; crane_controls2.py rerun gives 58 % shown at 9 % wrong or 98 % at 51 % wrong when the limit is set on one half of the walk
- P4.4.6 (weaker): the run was on the east side only, which hears almost nothing (0.04); ruled out for that side of G502, not for the method
- P4.4.10 (weaker): same east side run; failed there, the west side was not tried
- P4.4.11 (wrong): reran crane_door_gaps.py with BOX=1 (no adding with phase): a 7 place median gives 0.76 and 0.18, 5 places 0.75. The 0.65 had only a 3 place median. The along wall median does the work, adding with phase does not
- P4.4.14 (wrong): BOX=1 with median of 5, 7 or 11 places gives 0.18 at 1 % wrong, not 0.00 to 0.09. What holds: marks need some smoothing along the wall, a median of 5 or more is enough
- P4.4.20 (weaker): crossed polarisation is ruled out for flat walls; DECISIONS.md also has HH minus VV of 13 to 29 dB, so two linear channels are not shown to be useless
- P4.5.18 (weaker): numbers reran (0.76 without east, 0.56 without west); which side to scan first cannot be taken from one villa
- P4.7.1 (weaker): holds for the mirror like echo off a flat wall; edges and corners still scatter to other heights
- P4.7.19 (weaker): geometry only, no upstairs scan was scored
- P4.9.16 (weaker): G501 also had corrected edges, so two things changed at once; the failure cannot all be put on garden distance
- P4.10.17 (weaker): the two scorers agree on this scan; the second was not written by a person and may share the method
- P4.10.20 (weaker): opened the picture: both doorways are drawn across in part, not one; about 2 m of the long wall is missing
