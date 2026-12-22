# Mole checks Bat (all 31 rows marked solved or ruled out)

| item | verdict | what I opened or redid |
|---|---|---|
| P5.8.7 | ok | Compared with sim/lab/things_physics.py output, which I ran myself: the three material values match. |
| P5.8.13 | ok | Follows from what an echo carries; wood, chipboard values in sim/lab/things_physics.py output, which I ran myself overlap. |
| P5.8.14 | ok | No echo carries fixing or weight; nothing to recompute. |
| P5.8.19 | weaker | Read sim/lab/things4_house.py: each box stores its sides, not the antenna rows. Holds as: we can list which sides saw it. |
| P5.9.1 | ok | Fridge +10.3, washer +12.2, metal chair +10.0 dB in sim/lab/things_physics.py output, which I ran myself (best row, 2 m deep). |
| P5.9.4 | ok | Chipboard and wood values and through losses match sim/lab/things_physics.py output, which I ran myself. |
| P5.9.7 | ok | Reran sim/lab/bat_slabs.py: -35.1 and -0.1 dB. |
| P5.9.8 | ok | Reran bat_slabs.py: -12.2 and -12.1 dB. |
| P5.9.9 | ok | Reran bat_slabs.py: water 10 cm -2.0 and -57.3 dB. |
| P5.9.10 | ok | Mirror behaviour and the small face warning are in the doors and furniture handover. |
| P5.9.18 | ok | 5 cm and 23 cm match sim/lab/things_physics.py output, which I ran myself. |
| P5.9.19 | ok | Reran bat_slabs.py: -0.6 and -23.3 dB. |
| P5.11.3 | ok | My own pooling rerun showed no cannot tell; the four solve JSON files hold 4+10+10+8 = 32 doorways with blind 0. |
| P5.11.5 | ok | Signal doors log says true walls only for both frozen versions. |
| P5.11.12 | ok | 293 pieces in 27 villas is in docs/agents/2026-12-22/doors_furniture.md lines 54 and 70; the file Bat cites lacks the 293, so add that one. |
| P5.11.13 | ok | Read the four solve JSON files: shut False appears 4 times in G503 and 5 times in G504 only. |
| P5.11.14 | ok | 9 open doorways confirmed; the range 0.63 to 0.81 belongs to version 2 (version 1 is 0.65 to 0.75). |
| P5.11.16 | ok | 0.113 found and 0.864 wrong are in the handover table. |
| P6.1.1 | ok | Opened arXiv 2509.11767 page 1: 1 to 12 mm. Wavelength 6 to 19 cm from 1.6 to 4.8 GHz. |
| P6.1.2 | ok | Same page: 0.01 to 0.5 mm. The last sentence is an inference from our power, not a test. |
| P6.1.7 | ok | Read the Peabody PDF text: 20 cm concrete person found when walking; 1 W peak transmit. |
| P6.1.12 | ok | I had opened the same FLIR page: walls block it. |
| P6.1.19 | weaker | docs/agents/2026-12-22/people.md has nothing on rifles (searched rifle, weapon, gun, armed). Holds as: untested, we do not claim to see a weapon. |
| P6.2.4 | ok | Peabody text: standing with held breath is missed through 20 cm concrete, walking is found. |
| P6.2.11 | weaker | Paper text: the 9 and 13 dB are medians squared; its own average is a quarter of front (6 dB) and means are 0.54 and 0.35 (5 and 9 dB). Holds as: about 5 to 13 dB lower from the side. |
| P6.3.1 | ok | lit_pointbody.md lines 51 to 58: the extremes include bistatic angles up to 90 degrees. |
| P6.3.10 | ok | Peabody text matches all three wall cases. |
| P6.3.14 | ok | Reran bat_slabs.py: -0.7 dB; paper says sweatshirt does not significantly degrade breathing. |
| P6.3.15 | ok | Reran bat_slabs.py: -0.6 and -12.1 dB; paper Table III lying under blanket 14 against 14 breaths per minute. |
| P6.3.16 | ok | Reran bat_slabs.py: -57.3 dB. |
| P6.4.1 | ok | people/paper.md: 1.0 m gives +3.9, +4.5, +2.0 dB. |
