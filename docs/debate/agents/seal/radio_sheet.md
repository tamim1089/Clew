# Radio sheet at 22 m (Seal, 22 December)

All calculated unless a row says otherwise; nothing measured by us. Sums: sim/lab/seal_radio_sheet.py.

**Band.** People at the free 25 mW level live in 2.40 to 2.4835 GHz. Taking a swaying pole out needs 320 MHz unbroken between 1.3 and 4.0 GHz (Bat, simulated), which needs a police permit.

**People** (Owl, simulated, 8 min, two units, standing / sitting / lying): 25 mW from a 2.8 m pole 0.71 / 0.22 / 0.09; 25 mW from 6 m 1.00 / 0.53 / 0.24; 2.5 W with permit from the pole 0.99 / 0.85 / 0.77. Owl says these carry 2 dB too much antenna gain, so read them as high.

**Power.** Each radio runs from a USB 3 port (at most 4.5 W, the port's limit). Laptop draw not measured.

**Parts.** docs/hardware.md.

| row | answer | 20 m |
|---|---|---|
| P1.9.7 | solved | 20 m: walls are not limited by noise: an inner wall 5 m in is 19 dB over noise through the garden wall even at 1 microwatt, and 25 mW adds 44 dB (calculated, Otter and Lynx). |
| P3.5.10 | ruled out | 20 m: a pulse gives the same echo to noise as stepped tones at equal energy, so it buys nothing; two boxes already remove the leak that time gating would have cut (calculated). |
| P3.5.17 | ruled out | 20 m: changing the waveform adds no energy; extra dwell on a quarter of the time is at most 1.0 dB (calculated), and a sitting person from a pole is 10 dB short. |
| P3.6.12 | ruled out | 20 m: a shaped plate to isolate sender from listener is not needed: two boxes some metres apart do that job (calculated) and no plate is on the list. |
| P3.7.9 | hardware | 20 m: a router 3 m from the person as sender gives about 52 dB more echo than our 25 mW from 22 m, 32 dB if it is on 1 % of the time (calculated, air time assumed). Its place is unknown, so it says somebody moves, not where. Bench: one router inside, two receive ports outside. |
| P3.7.10 | ruled out | 20 m: an idle phone sends about 0.5 packets a second and breathing needs more than 1 a second (calculated from the measured packet rate of others). |
| P3.7.11 | ruled out | 20 m: a mast 500 m away (1 kW assumed) gives a person echo 79 dB over noise in 120 s, so noise is fine, but its 20 MHz gives 7.5 m cells: no room or place (calculated). |
| P3.7.13 | hardware | 20 m: no shared clock on paper: dividing by the direct signal cancels both clocks (calculated, Lynx). Proof is step A test 0 and 1 on two boards. |
| P3.7.14 | hardware | 20 m: the direct signal at 29 to 53 m is -70 to -82 dBm against -81 needed (calculated), so the margin runs from -1 to +11 dB; a person on the line breaks it. Test on two boards. |
| P3.8.11 | solved | 20 m: a 12 bit converter at 30 MHz leaves 159 dB of noise range in a 0.1 Hz bin against 112 dB needed (calculated, ideal converter; spurs and clock wobble are separate, test 1). |
| P3.8.14 | solved | 20 m: losing 20 % of tones costs 1.0 dB and 50 % costs 3.0 dB (calculated); a jammer over the whole 2.4 GHz band stops the people radio, and the screen must then say not known. |
| P3.8.15 | solved | 20 m: for people one unit sends and the other listens, so they do not collide; if both send, random order spoils 4 % of 23 tones, 0.2 dB, and taking turns costs 3 dB (calculated). |
| P6.5.16 | solved | 20 m: noise matters for people at 25 mW: a sitter from a 2.8 m pole is 5 dB against about 15 needed (Owl, simulated); a front end 4 dB better still leaves 6 dB short, so it is a clear fail from a pole. |
| P6.9.12 | solved | 20 m: two units in one band: take turns or one only listens; random clashes cost 0.2 dB (calculated). |
| P6.11.4 | ruled out | 20 m: a phone moves with its owner and is no fixed sender; not part of the mission. |
| P8.7.5 | hardware | 20 m: others measured over 2 dB loss through a compartment fire at all their bands, up to 16 dB in one (summary only, no 2.4 GHz figure seen). A sitter from a pole is already short, so say not known in a fire; measure 2.4 GHz through flame. |
| P8.7.9 | hardware | 20 m: a 1 W police handset near 400 MHz, 2 m from our antenna, puts about -1 dBm at the input against the B210 maximum of -15 dBm: 14 dB over (calculated, no antenna rejection counted). Needs a high-pass filter; bladeRF maximum not looked up. |
| P9.1.20 | ruled out | 20 m: supply noise marks where wiring is live, not where a person is, and is 16 dB weaker from 22 m than from 1 m (calculated): not part of the mission. |
| P10.6.17 | solved | 20 m: a priced parts list for 20 m exists: first buy about USD 1,645, then about USD 1,105 plus EUR 1,050 plus AED 805, then about USD 865 plus AED 403 (prices opened today where marked). |
| P11.8.15 | solved | 20 m: a person at the house face gets 0.000004 W/m2 at 25 mW, 64 dB under the public level of 10 W/m2; at 2.5 W 44 dB under; an officer 0.5 m before the antenna at 2.5 W 11 dB under (calculated, ICNIRP 2020 table 5). Pacemaker level not opened. |
| P11.9.4 | ruled out | 20 m: the Mini-Circuits cable is not on the list; a 1 m SMA cable at USD 17 replaces it (opened), with about 1 dB loss each (assumed). |
| P11.9.16 | solved | 20 m: a 1.5 m copper pole 4 cm thick at 22 m echoes about -73 dBm, 114 dB over noise but 20 dB under the house wall mirror (calculated), so it can serve as a ruler only where it stands apart in distance. |
