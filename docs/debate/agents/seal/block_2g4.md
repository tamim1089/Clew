# Hollow block at 2.4 GHz: what has been measured

Seal, 2026-12-22. All straight on (normal angle) unless said.

## Sources I opened

| source | block and wall | plaster, damp | loss at 2.4 GHz | loss at other GHz | dip |
|---|---|---|---|---|---|
| Zhekov and others, [PDF](https://vbn.aau.dk/ws/files/287592036/mat_attenuation_VBN.pdf), Table I, Fig. 3(a) | cavity concrete block, two large holes, 21.2 cm, about 1 by 1 m wall, anechoic room | none seen in photo, damp not stated | V-V about 15 dB, H-H about 12 dB (read off the plot, measured) | 1.8: V-V about 15, H-H about 13. Mean 0.4 to 2.7: V-V 13.16, H-H 12.37 (stated) | yes, but elsewhere: H-H about 24 dB at 2.05; V-V climbs to about 28 dB at 2.7 |
| Wilson, Magis report E10589, [PDF](https://www.am1.us/wp-content/uploads/Documents/E10589_Propagation_Losses_2_and_5GHz.pdf), Table 3, Figs. 24 and 45 | cinder block 406 by 203 by 194 mm, one cross web, walls 31 to 35 mm, three stacked, small window | none, dry and wet | at 2.3: 6.7 dB dry, 7.4 wet (table, measured). Curve near 2.45: about 6.4 dry, 7.2 wet (read off the plot) | 2.0: about 8.4 dry. 5.25: 10.3 dry, 12.4 wet | no: 2.45 is a pass peak (least loss) |
| Stone, NISTIR 6055, [PDF](https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf) | US block, 194 mm thick | none, dry | no data: bands are 0.5 to 2.0 and 3 to 8 GHz | team's reading: 10.9 at 1.6, 14.9 at 3.2, 14.8 at 4.8 | not visible in this band |
| Muqaibel and Safaai-Jazi 2008, [PDF](https://faculty.kfupm.edu.sa/EE/muqaibel/research/papers/J9%20UWB%20Through%20wall%20radar.pdf) | concrete block with holes, 19.45 cm | not said here | no value in this paper | none | text says block loss tangent "seems to exhibit a resonant behavior at several frequencies" |

Also opened, no hollow block curve found: ITU-R P.2040-2 (word search for block, hollow, periodic), ITU-R P.2346-0, NTIA 96-326 (modelling), Anderson and Rappaport 2002 (2.5 GHz, table has no block).

Not opened or not found: Savov and Herben, COST 231, Ofcom.

Gulf block: I found no measurement in my searches. That is not proof none exists.

## Our drawn block, for comparison (calculated, sim/lab/things_physics.py block(), run today)

One pass, 2.44 GHz, G501 to G508: inner walls 11 to 23 dB, outer walls 7 to 26 dB. Where the worst loss falls between 1.8 and 3.0 GHz moves from villa to villa (2.06 to 3.00 GHz). Bat's 19 dB (5 to 63) is outer plus inner, there and back, against the 1.6 to 4.8 GHz mean.

Rough same sum for the measured 21.2 cm wall, used for both walls, against its own 0.4 to 2.7 GHz mean (my arithmetic, different reference band): about +12 dB (V-V) or -4 dB (H-H). For the cinder block, 2.45 is better than its average.

## Does the dip exist in measured walls?

Dips somewhere between 2 and 3 GHz: **yes**, in one of the two measured blocks. A deep dip at 2.40 to 2.48 GHz: **not seen** in either. For the local plastered block: **unknown**. Two samples, neither plastered nor local, cannot settle it. They give 6 to 15 dB at 2.4 GHz.

## Need hex (did not load or not found)

- Honcharenko and Bertoni 1994, IEEE TAP 42(2):232-239, [entry](https://www.semanticscholar.org/paper/Transmission-and-reflection-characteristics-at-in-Honcharenko-Bertoni/ed0fd3af5b1ae134f5322798a184e63aa12ce9d8)
- Muqaibel and others 2005, IEE Proc. MAP 152(6):581-588, the block loss curve, [refused](https://www.semanticscholar.org/paper/Ultrawideband-through-the-wall-propagation-Muqaibel-Safaai%E2%80%90Jazi/054ef8688d57f0b89cbb9cbcdbc629f1fccdcefa)
- Maaref and others 2013, 20 cm hollow block, [refused](https://onlinelibrary.wiley.com/doi/10.1155/2013/602716)
- RCWA block wall paper with experiment, [ResearchGate](https://www.researchgate.net/publication/224753234_Rigorous_Coupled-Wave_Analysis_of_Radio_Wave_Propagation_Through_Periodic_Building_Structures) (summary only, not opened)

## Home test that would settle it (one wall, two devices)

Needs hex's yes, since it is at a house wall. Nothing is fixed to or touches the wall.

1. Pick a plastered block wall with no door or window within 2 m. Note thickness.
2. Sender: a router or a phone hotspot, 50 cm from one face. Receiver: a laptop or phone, 50 cm from the other face, same height. On Linux `iw dev <name> link` shows signal in dBm; on Android any Wi-Fi analyser app.
3. Read channels 1, 6 and 11 (set on the router). Ten spots, stepping 5 cm sideways, both devices moved together. Repeat with both turned on their side.
4. Repeat in open air at the same separation (50 + wall + 50 cm), same orientation.
5. Loss = open-air median minus through-wall median, per channel and orientation.

Reading (my thresholds, from 13 to 15 dB expected and 19 dB two-wall extra being about 5 dB per pass):

- **Kills the 2.4 GHz plan:** 19 dB or more on all three channels in both orientations.
- **Dip not there:** 16 dB or less on at least one channel. Use that channel.
- **Between:** unclear. Try a second wall, then a proper antenna pair and analyser.

Limits: phones step in whole dB and may change power. Signal can leak round through ceiling or openings, which makes the wall look better than it is. A kill is safer to believe than a pass. One inner wall does not test the outer wall.
