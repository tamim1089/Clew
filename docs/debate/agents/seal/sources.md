# Seal: sources, how much was read, the sentence that mattered

| Source | Read | What mattered |
|---|---|---|
| Zhu et al., NDSS 2020, https://www.alphaxiv.org/abs/1810.10109 | part (pages 1-3, 9-11) | One receiver within 2 m outside the wall detects movement per room: 86.8 % with 2.9 % false with one device per room. It cannot tell people from pets and needs movement. |
| Walker and Saxena, EuroS&P 2022, laser vibrometer, https://nsaxena.engr.tamu.edu/wp-content/uploads/sites/238/2023/10/Laser_Meager_Listener_A_Scientific_Exploration_of_Laser-based_Speech_Eavesdropping_in_Commercial_User_Space.pdf | part (pages 1, 3, 5, 6, 11, 14) | Normal live speech does not leak measurably; through window glass almost no words. |
| Felber, acoustic through-wall sensor, https://www.alphaxiv.org/abs/1507.01479 | part (pages 1, 2, 7-15) | Still people behind a 4.3 cm wooden door with marginal signal, transducers on the barrier. |
| Naotunna et al. 2026, passive Wi-Fi through wall, https://www.alphaxiv.org/abs/2609.12443 | part | Shows people crossing the line between router and receiver in offices; no still person, no detection rate. |
| Rauf et al. 2026, Sionna against a VNA, https://www.alphaxiv.org/abs/2605.10352 | full (6 pages) | Errors up to about 12 dB in received power, from materials and near field. |
| Ying et al. 2026, ray tracing against measurements, https://www.alphaxiv.org/abs/2609.06077 | full (6 pages) | Raw ray tracing is 19 to 23 dB off per path in cluttered rooms; missing clutter dominates over material values. So our simulated scores are optimistic about the inside. |
| TDRA UWB and SRD rules V5.0, 2023, https://tdra.gov.ae/-/media/About/regulations-and-ruling/EN/UWB-and-SRD-Regulations-50.ashx | part (pages 12, 17-24) | 25 mW radiodetermination at 2400-2483.5 MHz; generic wideband -85 to -70 dBm/MHz below 6 GHz. |
| Ting, UCLA thesis 2014, meters and occupancy, https://escholarship.org/content/qt6rf7x5x9/qt6rf7x5x9.pdf | part | Power data gives occupied or not (about 90 % quoted from Chen 2013); water alone is weak. |
| FLIR on thermal cameras and walls, https://www.flir.com/discover/home-outdoor/can-thermal-imaging-see-through-walls/ | summary only (search) | Cameras read surface heat only. |
| Footstep range reports (Aberdeen trial and others) | summary only (search) | Walking heard outdoors at 10 to 35 m, one trial 64 m mean; nothing from indoors to outside. |
| Drone photo survey, https://doi.org/10.52939/ijg.v22i7.5078 | abstract only | 3D error 4.6 cm, lengths 1.2 cm, vertical 2.9 cm. |

| ETSI EN 302 066 V2.2.1, https://www.etsi.org/deliver/etsi_en/302000_302099/302066/02.02.01_60/en_302066v020201p.pdf | part (introduction, scope, 4.3, 4.5, annexes B, C) | A wall radar works in contact or within 1 m, beam into the wall, with a hand-release switch; step-frequency mean = peak + 10 log(dwell / scan time). |
| PDG cosmic rays 2021, https://pdg.lbl.gov/2021/reviews/rpp2021-rev-cosmic-rays.pdf | part (flux paragraph) | About 70 vertical muons per m2, s and sr. |
| GPS SPS standard 2020, https://www.gps.gov/sites/default/files/2025-07/2020-SPS-performance-standard.pdf | part (one line) | -158.5 dBW minimum for L1 C/A. |
| IAEA GSR Part 3 lecture slides, https://www.u-tokai.ac.jp/uploads/2025/04/2025_04_GSR-Part-3.pdf | part (justification slides) | Human imaging for concealed objects is listed as needing justification. |
| CG-6 gravimeter brochure, https://microglacoste.com/wp-content/uploads/2019/01/CG-6-Brochure_R5.pdf | part (spec table) | Reading step 0.1 microGal, repeatability 5 microGal. |
| ETSI EN 300 392-2 (TETRA), https://www.etsi.org/deliver/etsi_en/300300_300399/30039202/03.08.01_60/en_30039202v030801p.pdf | part (lines on carrier width) | 25 kHz carriers. |
| Non-line-of-sight review, https://www.alphaxiv.org/abs/2104.13807 | summary only | Reads reflections from a relay surface. |

| Passipedia outdoor thermography, https://passipedia.org/planning/thermal_protection/thermal_protection_works/insulation_increases_comfort_-_evidence_no.3_outdoor_thermography | summary only | Furniture along an outer wall acts as inside insulation and changes wall temperature. |

Searched and not found (words used): CO2 outside a window gap to find people; contact microphone breathing through concrete block; LibreVNA through-wall breathing; UAE police through-wall radar permit; a measured study of inner walls or furniture seen by thermal camera from outside on a hot-climate night.
