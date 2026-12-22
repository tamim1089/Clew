# Hardware spec: mast rows for walls, knee rows for furniture, sub-10 ms sweeps (simulated)

Date: 2026-12-13. Every line says where its number comes from: simulated (Sionna RT 2.2.1 with diffraction on, villa A for choices, villa B held out), modelled (a derivation), source (a document), or open (not tested). No line has been measured on real hardware.

## Lines the simulation supports

| Part | Spec | Evidence | Status |
|---|---|---|---|
| Wall rows | Two element rows at 3.0 and 3.4 m (mast or vehicle mount) | Facing walls get dots on 77 to 78% of their length, ghost dots 7 to 8%, hits 0.74 to 0.79, on A and held-out B | simulated |
| Row spacing | 0.4 m between the two rows of a pair | The ghost filter compares the two rows: a real wall sits at the same depth from both, an echo off a horizontal edge moves 0.13 to 0.22 m | modelled, then simulated |
| Furniture rows | Two rows at 0.3 and 0.7 m (knee) | Updated 2026-12-14. Rows at 0.3 and 0.7 m put dots on beds, sofas, a table, a wardrobe, a washing machine and shoes. The earlier count of 9 objects included two people drawn as mesh bodies, which are not valid (Sionna gives flat facets the echo of an infinite mirror). With the polarisation test (abs(VV/HH) over 4 dB marks an edge) and the facade back-face fix, ghosts are 0.15 / 0.09 / 0.17 on A and 0.11 / 0.05 / 0.20 on B at z 0.30 / 0.50 / 0.70 m, but only 4 to 6 objects per height are found against the 7 the gate T6 requires | simulated |
| Knee row power | Legal power is 17 to 20 dB short for deep furniture at knee height (T6 fails at +10, +13, +15, +17 dB and passes at +20 dB, simulated sweep 2026-12-14) | The T6 rule passes only with 20 dB more signal: 100 uW EIRP per tone against the TDRA limit of 1 uW (the simulator's P_INST, 1e-6 W). x100 dwell would be 1333 s of pair time per metre of walk, not walkable. Bookshelf, fridge, oven, dining table and chairs get no dots at knee height in any run, even with noise off. At +15 dB (x31.6) A gives 7 / 6 / 7 objects. Routes are open: a police exemption in the TDRA ruling (E19), or knee imaging limited to the front rooms. Routes are under research in [power_budget_2026-12-14.md](../one-side/power_budget_2026-12-14.md), written by another agent on 2026-12-14. The numbers in this row come from docs/research/one-side/levers_2026-12-12.md | simulated; the 100 uW to 1 uW step is modelled from code constants |
| Chest rows | Not for walls | With diffraction they cover the 5 m wall on 0 to 24% of its length | simulated |
| Band | 1.612 to 4.8 GHz, 401 stepped tones | Starting at 1.612 instead of 1.6 GHz (out of the satellite navigation band) changes nothing: hits 0.75 to 0.77 against 0.75 to 0.78 | simulated; legality open (E19) |
| Sweep time | One transmitter's 401-tone sweep in 10 ms or less | Point targets lose 0.34 dB at 70 deg; 20 ms loses 1.36 dB, 50 ms 8 dB. Walls parallel to the walk lose nothing | modelled |
| Receive chains | 16 in parallel preferred; 4 acceptable | Hits 0.75 to 0.78 (16), 0.69 to 0.72 (4), 0.58 to 0.60 (1); wall coverage 0.76 to 0.78 for all | simulated |
| Pose sensor | Random error at most 1 cm rms; sideways (y) drift at most 0.1% of distance walked (1.7 cm over 17 m) | Hits 0.77 to 0.79 at 5 mm, 0.74 to 0.75 at 1 cm, 0.56 at 2 cm, 0.21 at 5 cm. With layer stripping, drift 0.1% gives 0.71 to 0.79, 0.2% 0.68 to 0.76, 0.5% 0.57 to 0.73 with ghosts up to 0.27. Drift along the street costs nothing | simulated |
| Logging | Time stamp and pose for every transmit-receive pair | Needed by the sweep and pose results above | modelled |

## Lines the simulation cannot settle

| Question | Why it matters | What settles it |
|---|---|---|
| May we scan from 3 m on the street? | ETSI EN 302 066 Annex A expects the device within 1 m of the wall (audit 04-B001) | Written TDRA answer (E19) |
| Does the real wall match the simulated wall? | Every number above rests on the wall model | One block wall on a bench against its Sionna twin (E20); a wall coupon in openEMS or gprMax (E9) |
| People (any floor) | Chest rows 1.1/1.5 m plus mast rows 4.6/5.0 m find a standing person on either floor in 12 of 12 scans and put them on the right floor; 38 extra blobs per scan remain (simulated, point bodies, m4_hybcal_v4.json); a house-free test gives 36 with two rows and 63 with three (m4_noshakefix_fs2g/fs3g.json), so they come from imaging this layout | No third row for now: in the house-free test it added extras. The fix is in the detector, not the hardware; see GOALS.md C1 to C5 and docs/research/audit/NIGHT_2026-12-14.md |
| People upstairs | Plain concrete slab loses about 51 dB one way at 3.2 GHz (NIST, measured, audit 03-B001) | Upper pole rows (4.6, 5.0 m) look in level with the first floor, so the slab is not in the way: P4 upstairs found 12 of 12, right floor 12 of 12, called human 12 of 12, echo strength within 0.4 dB of the body model (simulated, point bodies, 2026-12-14) |
| The real antenna element | The model uses a 3GPP 65 deg patch with 30 dB front to back, not a bought part | Pattern measured on the bench (E12) |
| Synthesiser covering 1.6 to 4.8 GHz | TI LMX2595 ramps do not cover the band in one chirp (audit 05-B004) | Spectrum analyser test (E10), or stepped tones in segments |
| Corners and side walls | 28 to 33% of corners found, simulated before diffraction | Open; dual-pol bench balance first (E14) |

Stop rule (PIPELINE.md): if E9 or E20 miss by more than 6 dB, stop buying and recompute every number here.
