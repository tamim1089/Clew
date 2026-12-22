# Hardware, physics and the skeptic's case

Written 22 December 2026, about 04:00. Labels: SOURCE (a paper, standard or datasheet), MODELLED (my arithmetic), HYPOTHESIS (not checked).

## Bottom line

1. A 144p interior picture from the street side with this hardware is not possible. Geometry blocks it first: the panel is too short and side walls reflect away. Power matters after that, for deep or damp walls. MODELLED.
2. Going down in frequency buys little through hollow block and costs legal power, resolution and antenna size. SOURCE + MODELLED.
3. A second or third viewpoint helps only if it is at a side, the back or above. No unit anywhere on the street side can get a mirror echo from a side wall. MODELLED (geometry).

## 1. The strongest "impossible" argument

### a) Vertical detail: about 8 usable rows, not 144

144 rows over a 7 m facade is 4.9 cm per row. A 0.45 m tall panel at 8 m and 3.2 GHz resolves 0.83 m (wavelength x range / (2 x aperture)). That is about 8 rows. 10 cm vertical detail needs a 3.8 m tall aperture; 5 cm needs about 7.6 m. MODELLED. The walk fixes the horizontal direction only.

### b) Side walls: no front-side position works

A flat wall that runs away from the street flips a ray's sideways direction and keeps its into-the-house direction. So the echo keeps travelling into the house. This holds for every transmitter and receiver at y < 0, monostatic or bistatic. A side wall comes back to the street only through a corner or second bounce, rough scatter or edge diffraction. MODELLED (plane-mirror geometry).

### c) Echoes sit far below the facade echo

Level of each target below the facade echo (facade 3 m away, block loss 11.3 / 15 dB one way, 3.2 GHz). MODELLED, script at the end.

| Target | Behind 1 block wall | 2 walls | 3 walls |
| --- | --- | --- | --- |
| Inner wall square-on, 7 m | 30 to 37 dB | 53 to 67 | 75 to 97 |
| Person 1 m2, 8 m | 45 to 52 | 67 to 82 | 90 to 112 |
| Furniture 0.1 m2, 8 m | 55 to 62 | 77 to 92 | 100 to 122 |

Range gating separates some of this. Sidelobes, antenna coupling, multiple bounces and ADC range do not go away with more power. The project audit (04, B012) says the simulator has no ADC or dynamic-range limit, so the real case is worse than the sim.

### d) Thermal noise: enough for one or two walls, not three

Assumed: 1 uW EIRP per tone, 8 dBi receive, 6 dB noise figure, 290 K, 2.1 s coherent (one 2.5 m stretch at 1.2 m/s), one receiver at a time, 13 dB needed. MODELLED. "N" counts walls crossed on the way in (the same again on the way out).

| Target | SNR with no wall | N at 11.3 dB (block) | N at 15 dB (block, 3 GHz) | N at 23 dB (damp, HYPOTHESIS) | N at 46 dB (solid concrete, 3 GHz) |
| --- | --- | --- | --- | --- | --- |
| Inner wall square-on, 7 m | 74 dB | 2.7 | 2.0 | 1.3 | 0.7 |
| Person 1 m2, 8 m | 60 dB | 2.1 | 1.6 | 1.0 | 0.5 |
| Furniture 0.1 m2, 8 m | 50 dB | 1.6 | 1.2 | 0.8 | 0.4 |

The front wall is the first wall. So a square-on inner wall behind the facade has over 40 dB of thermal margin. The sim still finds only 21% of such walls. So the likely limit is clutter, geometry or the detector. It matches "10x power barely helps". This is an inference, not yet tested.

For scale: MIT Lincoln Lab used 90 dB two-way loss for 20 cm solid concrete and 1 W peak at 2 to 4 GHz to get 20 m range on a person (SOURCE). 1 W is 60 dB more than our 1 uW.

### e) The nearest version that is possible (HYPOTHESIS)

- A floor-plan map, not a picture: facade openings and the first row of facing walls, depth good to about 5 cm, height only coarse.
- Moving or breathing people behind 1 wall, sometimes 2, as dots with a range and a side position. No body shape.
- Side walls only where a corner echo appears.
- Deeper rooms marked "not seen". No furniture or doors as shapes.
- A true picture of inner walls needs views from another face or from above, and tall vertical aperture.

## 2. Lower frequency

### One-way loss per wall, dB (NIST IR 6055 regression curves, dry unless noted). SOURCE, evaluated by me

| Wall | 0.5 GHz | 1 GHz | 2 GHz | 3 GHz |
| --- | --- | --- | --- | --- |
| Hollow block 203 mm | 8.2 | 11.5 | 11.3 | 15.0 |
| Hollow block 406 mm | 13.2 | 17.3 | 17.9 | |
| Brick 89 mm | 0.5 | 3.7 | 5.4 | |
| Brick 178 mm | 3.4 | 5.5 | 7.6 | |
| Solid concrete 102 mm, mix 1 | 9.7 | 12.2 | 14.9 | 23.5 |
| Solid concrete 203 mm, mix 1 | 19.8 | 23.1 | 28.6 | 46.3 |
| Solid concrete 203 mm, mixes 2 and 7 | 18 to 25 | 22 to 28 | 29 to 31 | |

The 3 GHz column comes from a different antenna set (3 to 8 GHz) and some curves jump between the two sets, so treat 2 to 3 GHz steps with care.

### ITU-R P.2040-4 slab, one way, dry, normal incidence. SOURCE coefficients, MODELLED slab

| Slab | 1 GHz | 2 GHz | 3 GHz | 4.8 GHz |
| --- | --- | --- | --- | --- |
| Concrete 200 mm | 7.8 | 12.7 | 17.0 | 23.9 |
| Brick 100 mm | 3.3 | 3.5 | 2.8 | 3.8 |
| Plaster 13 mm | 0.4 | 0.9 | 1.3 | 1.2 |
| Damp concrete 200 mm (eps 8, sigma 0.15 f^0.5) HYPOTHESIS | 19.4 | 26.6 | 32.2 | 40.1 |

NIST concrete is much lossier than ITU concrete. Extra moisture in the NIST panels may be why (HYPOTHESIS; I did not find their moisture state). Moisture reports I saw only as search snippets: 6 to 12 dB extra in wet concrete (Tampere 2019), and 4.5 to 8.3 dB on sprayed aerated block at 2.4 GHz (Koppel 2017).

### A 0.5 to 2 GHz band doubles the range cell and needs large antennas

| Band | Range cell | Wavelength (mid) | Vertical cell, 0.45 m panel at 8 m | Aperture for 10 cm at 8 m |
| --- | --- | --- | --- | --- |
| 1.6 to 4.8 GHz | 4.7 cm | 9.4 cm | 0.83 m | 3.8 m |
| 0.5 to 2.0 GHz | 10 cm | 24 cm | 2.1 m | 9.6 m |
| 3 to 8 GHz | 3.0 cm | 5.5 cm | 0.48 m | 2.2 m |

MODELLED. Further costs:

- Antenna: about half a wavelength at the low edge, so about 30 cm per element for 0.5 GHz. A patch cannot cover 4:1; it needs a Vivaldi or similar.
- AKELA's own trade study (SOURCE): 500 to 2000 MHz had 21.9 dB two-way wall loss against 35 dB at 2900 to 3400 MHz, but lower antenna gain and worse isolation. Net score 10.7 against 10. The 13 dB wall saving nearly vanished.
- UAE: the project's reading of TDRA V4.0 gives -65 dBm/MHz at 1.0 to 1.6 GHz against -51.3 at 1.6 to 3.4 and -41.3 at 3.4 to 5 (SOURCE, `one-side/A_hardware.md`). V4.0 has been replaced, and the 3 m stand-off may not fit that class at all (audit 04, B001).

Verdict: keep 1.6 to 4.8 GHz for hollow block. Low band is worth it only for solid damp concrete, where it saves 18 to 23 dB per pass (NIST 203 mm, 1 vs 3 GHz), and it needs written permission.

## 3. More units and other viewpoints

| Idea | What physics says | Cost and catch |
| --- | --- | --- |
| Units at front garden-wall corners | Adds bistatic angle. Cannot get mirror echoes from side walls (1b). | Low value for walls. |
| Unit or walk along a side face | Side-running inner walls become square-on. Same block loss as the front. | Needs access to the side yard. Coherent combining needs shared timing, or use each unit's own echo and add power. Best next test. |
| Unit at the back, listening to the front transmitter | Transmission measurements: each path's loss and delay says what is between. Two drones with Wi-Fi power only built a 3D binary map of a 2.96 x 2.96 x 0.5 m walled area using 3.6% of measurements (Karanam and Mostofi 2017, SOURCE). | Needs access behind the house. A small test area, not a villa. |
| Drone above the roof | A vertical wall and the floor make a corner that sends a ray from above straight back, for walls in both directions. Also gives the tall aperture. | Roof slab: two-way 26 to 34 dB dry ITU (2 to 3 GHz), 57 to 92 dB at NIST 203 mm mix 1. Reinforcement and insulation not included. Top floor only. I found no experiment that images rooms through a concrete roof. |
| Second array at 90 degrees | AKELA put a second array on the side of a concrete fire tower: target location and cross-range improved, outer walls appeared (SOURCE). | They report no vertical discrimination. |
| Passive radar on the house Wi-Fi | UCL work detects Doppler from moving people (SOURCE, part read). A 20 MHz channel gives 7.5 m range cells (MODELLED). | No wall map. The project already uses the router as a second source. |
| RIS (steerable reflector) | It redirects beams, shown for corners at 5.5 GHz (SOURCE, part read). | Must sit where a radio could sit instead. A radio is better. HYPOTHESIS. |

Cost option only, nothing to buy: the project's recipe lists a LibreVNA at USD 650 to 700 as one bench radio (price checked by the project, 12 December).

## 4. What commercial devices show

| Device | Band | Range and output | Source |
| --- | --- | --- | --- |
| Camero Xaver 1000 | Not on datasheet. Jane's (search snippet) says the family uses 3 to 10 GHz | 42 m, 120 degrees, 91 x 91 cm, 16.5 kg. "3D visual display of live and static objects". Lists "Room general layout, including dimensions and major infrastructure elements". No resolution figure | vendor datasheet |
| Camero Xaver 800 | UWB | about 20 m, 80 degrees, 32 lb. Locations of people and approximate room dimensions | NIJ survey 2012 |
| Camero Xaver 400 / 100 | 2 to 10 / 3 to 10 GHz | 20 m / 8 m, USD 47,500 / 9,000 (2012) | NIJ survey 2012 |
| L3 Range-R | 3.18 to 3.42 GHz | 15 m, Doppler, one number for distance, USD 6,000. A 240 MHz band is a 62 cm range cell (MODELLED) | NIJ survey 2012 |
| Lumineye | not published in what I read | 50 feet in open air; distance of a moving or breathing person only, "doesn't tell the user whether the subject is to the right or left" | TechCrunch 2019 |
| Walabot | 3.3 to 10 GHz (US), 6.3 to 8 (EU) | Short-range imaging into materials, not a through-wall room imager | vendor tech brief |
| Cambridge Prism 200 | 1.6 to 2.2 GHz | about 20 m, people in 2D/3D | NIJ survey 2012 |
| AKELA standoff prototype | 0.5 to 2 GHz, later 2.9 to 3.6 | 2D range and cross-range map of movement; 30 m through reinforced concrete (their claim, with FCC waiver power far above ours) | AKELA final reports |
| VAWD STORM | not found | listed in the NIJ survey; I did not extract specs | |

Field test (NIJ, March 2014): through 8-inch cinder block with the device against the wall, Range-R detected 100% of moving and 33% of still people. SOURCE.

None of the documents I read shows a measured picture of doors and furniture from any of these devices.

## 5. The one experiment for tonight

**Add one walked pass along each side face, and score walls by direction.**

Setup, on the held-out villas with the existing pipeline:

1. A: front walk only (current).
2. B: front walk plus a pass along x = -2 and x = 17 (y from 0 to 12 m), same panel, same band and power. Process each pass alone, then merge detections in the plan frame (no phase coherence between passes).
3. Control, run first: front walk with `noise=False`. If facing-wall recall stays near 21%, noise is confirmed as not the limit.

Expected (HYPOTHESIS): side-running inner walls go from about 0 to roughly the rate facing walls get from the front (about 15 to 35% at a similar false rate). Total wall recall rises.

What kills it: side-running walls seen from the side stay under 10% at a false rate of 18% or less. Then geometry was not the only blocker, the detector fails even on square-on walls through one wall, and more units should wait until the detector is fixed. It is also dead as a product if police cannot reach the side of a villa; a drone or placed unit would then be the only way, and that needs its own test.

## Sources

[full] means the whole document was read. [part] means the relevant sections or figures.

1. NIST IR 6055, Stone 1997, [part]: https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf
2. ITU-R P.2040-4, September 2025, [part, Table 3]: https://www.itu.int/dms_pubrec/itu-r/rec/p/R-REC-P.2040-4-202509-I!!PDF-E.pdf
3. NIJ, Through-the-Wall Sensors test and evaluation, March 2014, [part]: https://www.ojp.gov/pdffiles1/nij/grants/245944.pdf
4. NIJ, Through-the-Wall Sensors for Law Enforcement market survey, 2012, [part]: https://ojp.gov/pdffiles1/nij/nlectc/240729.pdf
5. AKELA, Through the Wall Standoff Detection, 2012, [part]: https://www.ojp.gov/pdffiles1/nij/grants/240231.pdf
6. AKELA, Standoff Through-the-Wall Imaging Sensor, 2011, [part]: https://www.ojp.gov/pdffiles1/nij/grants/233346.pdf
7. MIT Lincoln Lab Journal article on the through-wall MIMO radar (Peabody et al. 2012), [part]: https://www.ll.mit.edu/media/6271
8. Charvat, Ralston, Peabody, real-time through-wall imaging slides, [full]: https://archive.ll.mit.edu/mission/space/Thru-wall%20Imaging%20with%20realtime%20radar.pdf
9. Karanam and Mostofi, 3D through-wall imaging with UAVs using Wi-Fi, IPSN 2017, [part]: https://web.ece.ucsb.edu/~ymostofi/papers/IPSN17_KaranamMostofi.pdf
10. Camero Xaver 1000 datasheet, [full]: https://camero-tech.com/wp-content/uploads/2022/06/Camero-Xave-1000.pdf
11. Yasmeen et al., around-the-corner radar with RIS, Feb 2026, [part]: https://arxiv.org/abs/2602.11471
12. UCL passive Wi-Fi radar with a stand-alone access point, [part]: https://discovery.ucl.ac.uk/id/eprint/10103371/1/Passive%20WiFi%20Radar%20for%20Human%20Sensing%20Using%20A%20Stand-Alone%20Access%20Point.pdf
13. Walabot tech brief, [part]: https://cdn.sparkfun.com/assets/learn_tutorials/7/2/4/walabot-tech-brief-416.pdf
14. TechCrunch on Lumineye, 2019, [full via fetch summary]: https://techcrunch.com/2019/08/16/lumineye-helps-first-responders-identify-people-through-walls/

## Links that did not load

- https://apps.dtic.mil/sti/pdfs/ADA571740.pdf (403)
- https://apps.dtic.mil/sti/pdfs/AD1014878.pdf (403)
- https://dspace.lib.cranfield.ac.uk/bitstream/1826/16860/1/Multistatic_dual-polarimetric_through-wall_3D-SAR-2021.pdf (403)
- https://research.utwente.nl/en/publications/one-sided-csi-based-sensing-in-adversarial-through-wall-settings/ (403, bot check, also in Brave)
- https://trepo.tuni.fi/bitstream/10024/129666/1/Impact_of_Concrete_Moisture_on_Radio_Propagation_2019.pdf (403)
- https://core.ac.uk/download/386141505.pdf (403)
- https://www.vawd.com/ (403, bot check)
- https://www.lumineye.com/ (404)
- https://www.camero-tech.com/xaver-800/ (404)

## Budget script

```python
import numpy as np
c=3e8; kT=1.380649e-23*290; NF=10**0.6; P=1e-6; Gr=10**0.8; lam=c/3.2e9; T=2.1
db=lambda x:10*np.log10(x)
wall=lambda d,G=0.33:(lam/(4*np.pi*2*d))**2*G**2            # flat wall square-on
point=lambda d,s:lam**2*s/((4*np.pi)**3*d**4)               # point target
for name,v in {'wall 7 m':wall(7),'person':point(8,1.0),'furniture':point(8,0.1)}.items():
    snr=db(P*Gr*v*T/(kT*NF))
    print(name, round(snr,1), [round((snr-13)/(2*L),1) for L in (11.3,15,23,46.3)],
          [(round(db(wall(3)/v)+2*N*11.3), round(db(wall(3)/v)+2*N*15)) for N in (1,2,3)])
for lo,hi in ((1.6,4.8),(0.5,2),(3,8)):
    l=c/((lo+hi)/2*1e9); print(c/(2*(hi-lo)*1e9), l, l*8/(2*0.45), l*8/(2*0.1))
```
