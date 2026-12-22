Written 2026-12-22 08:40:47, before any map of G501 with equal ray shares (sim/ray_share.py) existed. Simulated, one villa.
Test: sim/lab/lines4_stand.py (3108f05c2ac20e4a), tried on made-up maps only. A wall seen from one side stands out when its marks beat at least 95 % of the empty lines within 1.5 m of its depth. Sides west, east, back and boom, antennas above 1.9 m. Same walking distance as before.
Why: the first inner wall is 60 dB under the outer wall (lead). One more block wall costs about 2 x 14.4 = 29 dB, so the wall behind it is near -89 dB. What fills the floor is at -29 to -74 dB (lead).
1. One inner wall in front, 7 cases (front 5.00 and 6.28, back 7.14, west 6.01 and 7.37, east 8.99 and 13.35 m): 2 stand out (0 to 4).
2. Two or more in front, 4 cases (front 6.28, back 7.95, west 10.44, east 10.88 m): 0 stand out.
3. A true place with one wall in front beats an empty one 0.70 to 0.80 of the time; with nothing in front 0.90 or more.
4. If more than 4 of the 7 stand out, my estimate of the level is wrong and the 99 % goal looks much better than now.
