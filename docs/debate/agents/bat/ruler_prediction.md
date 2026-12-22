Written 23:20, before sim/lab/bat_ruler.py was first run (front wall ruler from the traced far pole file).
1. Full band 1.6 to 4.8 GHz, front wall window: moving straight towards the house is read to better than 0.1 mm (partly built in, see the script).
2. Sideways sway of 5 mm rms leaks into the depth reading by 0.2 to 1 mm rms in the middle place; 1 place in 10 is worse than 1 mm.
3. Adding the garden wall changes the middle error by less than a third.
4. Only the 2.40 to 2.48 GHz band: fails (over 1 mm), because the walls cannot be cut apart from each other and from the leak's tail.
Kill line for "a wall is a good enough ruler": error over 0.5 mm rms at more than 1 place in 4.
bat_ruler.py sha256 ae8d5165ac9a2d73, frozen 23:20 before first run
CHANGED after the first run (ruler_first.out): the reading was not followed look to look, so sways past a quarter wavelength (23 mm) wrapped. Fixed with np.unwrap. sha256 06b51072d9a3b832, 23:21. Nothing else touched.

## Result and what it means (23:25)
Simulated on traced far echoes (G502 front), sway pretended. 5 mm rms in both directions, error in mm, middle place (1 in 10), places over 0.5 mm:
- 1.6 to 4.8 GHz: front 0.10 (0.28) 1 %; front plus garden 0.07 (0.17) 0 %. 8 mm: 0.16 (0.57) 11 %.
- 2.3 to 2.7 GHz: front 0.03 (0.21) 8 %.
- 2.40 to 2.48 GHz: front 0.26 (0.69) 19 %; with the leak 19 dB stronger 2.45 (6.3) 100 %. Fails.
- Sideways sway hardly shows in a flat wall echo (0.01 mm crosstalk), so it is not measured by it either.
Prediction: 1 held; 2 wrong (crosstalk far smaller); 3 about held; 4 held.
Read with care: the toward-the-house part is mostly built in (every echo got the same path change, so only the mixing of leak and windows is tested; a slanted echo would differ by 1 - cos of its angle, 1.5 % at 10 degrees).
The real wall has and this one lacks: mortar joints and rough block, recessed windows, pipes and units on the face, plants and a gate moving in wind, people and cars passing, the radio's own drift between send and receive (it shifts all depths alike, so the wall ruler would take it out), antenna tilt.
Method: gate the front wall echo (5.6 to 6.8 m folded path, soft 0.3 m), phase of the band sum against the first look, followed look to look.

## The pole (point 2)
- Published: an 8 m locking pneumatic mast, 53 kg, unguyed, 0.34 m2 sail: 0.64 degree at 17.1 m/s (maker's sheet, https://www.willburt.com/wp-content/uploads/filebase/product_literature/1%208-8%200M%20HDL%20Product%20Literature.pdf, opened).
- Scaled by wind speed squared to 5 m/s (calculated): 0.055 degree, about 5 mm at the 8 m top; by height cubed about 2 mm at 6 m and 0.5 mm at 3.7 m, and only the gusting part moves in the breathing band.
- A light 6 m aluminium tube (50 x 2 mm, unguyed, 0.1 m2 on top): about 45 mm lean by my beam sum, gusting part perhaps 18 mm; 3.7 m about 9 and 3.5 mm. Guyed: much less, not calculated.
- Does the ruler save it: toward the house yes up to 8 mm rms. Sideways no: a flat wall cannot read it, and a person 20 degrees off straight ahead sees a third of it (5 mm becomes 1.7 mm). Needs the corner ruler or a stiff, guyed or short pole.
