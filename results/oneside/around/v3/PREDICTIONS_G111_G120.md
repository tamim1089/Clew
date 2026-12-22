# Version 3 of the wall rule on G111 to G120 (simulated). Written 2026-12-22 05:28:35, before any of their maps was opened
Frozen: sim/lab/lines.py db3f5264d74e972f, sim/lab/house_plan3.py 9517a4901a54ad88, background table results/oneside/around/v3/background.npz b688faa54a30cb90.
Settings: TH 300, LEAST 1.0 m, VETO 0.3, NEED 800, FARM 100, WEAK 0.3, BTOL 0.18, DULL 0.3. Soft maps: tools/err_sides.sh with RPX=0 STX=0 VCX=0 CFX=0 (no repeat filter, no layer shift, no row check, no coherence limit).
Tuned on G41 to G46 and G101 to G110 (16 villas): all inner walls: mean 0.851 false 0.043 | worst G104 0.49 middle G110 0.88 best G45 1.0. Version 2 on the same 16: 0.673 shown.
Predictions for G111 to G120, each villa scored once:
1. Shown, mean of ten villas: 0.70 to 0.88.
2. False marks under 0.08.
3. Version 3 shows more than version 2 in at least 7 of 10 villas, and fewer in at most 1.
4. Worst villa at least 0.40.
5. Four of the ten have damp outer walls (G111, G112, G116, G117): their mean is at least 0.55.
Known limits: the background table was learned with the plot wall 2.0 m from the house in every villa. Another distance needs a new table. A wall within 2.3 m of the outer wall is only drawn when the strict map has it.
