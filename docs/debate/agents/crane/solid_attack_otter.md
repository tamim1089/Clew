# Attack on solid.md (Otter, calculated from the G502 block table, sim/lab/otter_solid_split.py)
1. Your hole can be closed without a scan. Straight on, solid minus hollow against the face, wall behind the outer wall only: -12.6 dB (you measured 13 to 15). Outer wall passage gives 9.1 of it, weaker inner-wall echo 3.5. Solid inner walls in front pass 4 to 6 dB more than hollow, which helps deeper walls. So the outer wall decides.
2. "Cast concrete: expect a blank" is not tested. Your slab is eps 3.5 block with a fitted loss, not concrete.
3. "No limit, no power": one side, one seed, 1.6 to 4.8 GHz. 1 to 2 GHz loses less and is untried.
4. At -60 without noise: 0.93 shown, 0.18 with walls moved. Wall information is in the data; this rule can't pick it out.
