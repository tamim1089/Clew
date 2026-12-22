# First real test: one wall, one analyser, one breathing person

**Before transmitting:** ask TDRA or a licensed lab whether this bench test is allowed. Buy nothing: borrow the analyser and antennas (buying the smallest kit would be about USD 1,471, listed prices of 12 December). Steps 1 and 2 are cable only.

**Parts:** 2-port analyser (LibreVNA class), 2 wideband antennas (1.6 to 4.8 GHz), 2 coax cables, 2 loads, a cable joiner with 60 dB of attenuators, laptop, tape, a plastered 20 cm hollow block wall (at least 2 m wide, open behind), one adult.

**Layout:** antennas 0.3 m apart, 1.2 m high, 0.3 m from the wall face, beam into it. Person sits, chest 2.3 m from the antennas (about 1.8 m behind the wall). Nobody else within 5 m.

**Settings:** S21, 1.6 to 4.8 GHz, 401 points (8 MHz steps), 1 kHz IF bandwidth, output -30 dBm (1 microwatt). Keep cables and antennas fixed. Save every raw sweep with its time.

**Steps**
1. Loads on both ports, 2 min. This is the noise floor.
2. Ports joined through the attenuators, 2 min. This is drift.
3. Antennas on the wall, nobody behind, 5 min.
4. One antenna each side of the wall, face to face, 0.8 m apart; then the same without wall. The difference is wall loss.
5. Back to one side. Person sits, breathing normally, 2 min. Then holds still and counts breaths aloud for the record, 2 min.
6. Empty again, 5 min.
7. Repeat 5 and 6 with the antennas 1.0 m from the wall.

**Write down:** date, air temperature, wall thickness, block type, wet or dry, every distance to 5 mm, sweep time, each file name, when the person entered and left, breaths per minute.

**Predictions, written before step 1 (modelled)**
- Wall loss, one way, band mean: 11 to 15 dB.
- Wall echo phase: 7.7 degrees per mm of antenna movement at 3.2 GHz.
- Sitting person: a line at the breathing rate, at 4.6 m of there-and-back path, 10 dB over noise in 2 min with a typical analyser; 10 dB under with a poor one.

**What proves our simulation wrong**
- Measured wall loss more than 6 dB outside 11 to 15 dB.
- The empty runs show a "breather": false alarm, the method fails as it stands.
- Floor from step 3 predicts 10 dB or more for the person, and no line appears in either step 5 run: our person or wall numbers are at least 10 dB too hopeful.
- If the floor predicts under 10 dB, the test says nothing about the person. Say so, and rerun with 8 min per run (6 dB more).

Source of the levels: docs/research/one-side/G_buy_list.md and sim/lab/seal_senses.py part 11. Nothing here was measured.
