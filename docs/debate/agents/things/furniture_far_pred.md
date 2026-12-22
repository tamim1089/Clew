# Furniture from 20 m: prediction and rule, written 2026-12-22 23:15:24 before any map was computed by me (SIMULATED data)

Spot rule (sim/lab/beaver_far_spots.py): on Crane's face-referenced map of one pole file, local maxima in 0.5 x 0.5 m;
kept if the map 0.8 m to both sides along the wall is 6 dB or more weaker (so wall lines drop out); 10 strongest, 0.5 m apart.
A spot is a piece if it lies within 0.3 m of the box of a bed, sofa, table, chair, wardrobe, cabinet, kitchen or metal
appliance on either floor. Chance = the share of the searched area that close to such a box, binomial over 10 spots.

Predictions:
1. The strong spot at 1.6 m deep, 10.2 m along (G502 front) is not a thing in the house: it is the bounce between the house
   face and the metal gate 1.82 m in front of it (the gate ends at 10.34 along).
2. The soft spot at 3 to 4 m, 6 to 9 m along is no furniture either: stairs, or the gate's second bounce at 3.6 m.
3. Front and west pole, 10 spots each: matches no better than chance + 1 on either side.
