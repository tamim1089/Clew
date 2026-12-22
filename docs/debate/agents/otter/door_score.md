# Second score: wall or shut door (Otter, frozen 23:16:00)
sim/lab/otter_far_doorscore.py sha256 40b9a3c261a8b4218915bc8f62ffc4044334e055efd3e58c557d39d816e4accd. Lines: Crane's rule C unchanged (09fa4ab3...). Reported beside the strict score, never in its place.
Open doorways count as wrong. The idea came from seeing G502 west and front, so those two are practice only.

## Predictions for the unseen street sides (no G501, G503, G504 or G505 far front output seen by me)
| file | walls shown (same as strict) | wrong, strict (Crane) | wrong, with shut doors right |
|---|---|---|---|
| G501 front | 0.33 | 0.20 | 0.14 (0.08 to 0.20) |
| G503 front | 0.22 | 0.25 | 0.18 (0.10 to 0.28) |
| G504 front | 0.28 | 0.25 | 0.18 (0.10 to 0.28) |
| G505 front | 0.25 | 0.25 | 0.18 (0.10 to 0.28) |
The shown and strict columns are Crane's predictions, copied. Mine is the last column: doors explain about a third of the wrong lines, less than the four fifths on G502, because G502 is where it was found.

## Changed 23:37:30 after Mole: any doorway of a real wall counts, open or shut
New sha256 c5189b867aaff3a8bdcebe4093eafab21138b90db8dd99d304e116ad1eb0f694 (old 40b9a3c2...). Label: "wall here, door under it not known". Strict score unchanged.
Unseen front files already on disk at this time: raw_hollow_G503_front_far20_pole.npz . I have opened none of them and seen no score for them.
| file | wrong with doorways right |
|---|---|
| G501 front | 0.12 (0.06 to 0.19) |
| G503 front | 0.15 (0.08 to 0.25) |
| G504 front | 0.15 (0.08 to 0.25) |
| G505 front | 0.15 (0.08 to 0.25) |
