# Problem 2: the signal dies in the walls (16 Dec 2026)

Labels: measured / simulated / modelled / source / estimate. [full] = whole text read, [part] = pages named, [summary] = only a page summary seen.

## Question
Unknown: the change in dB of wall-echo power. Data: dry 203 mm hollow block loses 10.9 dB (1.6 GHz) to 14.9 dB (3.2 GHz) one way (NIST, measured); villa B echo is 19 to 47 dB under noise (simulated); legal tone power is 1 uW (source, via project files). Condition: at least +30 dB through 2 or 3 damp block walls, hardware under USD 7,000, power not raised.
One question: which one change of band, geometry or illumination returns 30 dB or more, and what does it cost in resolution?

## Answer in three sentences
No single change gives 30 dB on the same two-way path through all the walls. A transmitter inside the house gives about +70 dB (modelled) because the power is 50 dB higher and each wall is crossed once, but it sees only walls that mirror the router toward the street and it ignores our own signal. Looking over the garden wall through the gap under the edge beam gives +20 to +30 dB (modelled, 2 crossings removed) for 26 to 76 percent of ground-floor targets, and 0.5 GHz gives +20 dB (modelled) at 4.5 to 6 times worse range resolution.

## Papers read
- Zhekov, Nazneen, Franek, Pedersen, IEEE AWPL 2018, 400 MHz to 2.7 GHz, anechoic chamber [full]. Problem: how much walls, roofs and windows cut a radio link. Method: VNA plus two horns 5.1 m apart, sample 1 m x 1 m, loss = measured minus free space. Result (measured): solid block 99 mm 4.3 dB mean, cavity block 212 mm 13.2 dB (V) / 12.4 dB (H) mean, red brick 65 mm 5.2 dB, 10 low-E windows mean 23.6 dB (V) / 26.3 dB (H), worst about 50 dB. Quote: "the windows have the highest losses, among the tested structures, which can reach up to 50 dB." Assumes normal incidence, dry samples, no frame effects beyond the window. Our villa: normal incidence holds only for a horizontal ray; dry fails (damp is the question); window result holds.
- NIST IR 6055, Stone 1997 [part: abstract, set-up, tables 4.11 and 4.12, my own evaluation of the polynomials]. Method: spread-spectrum, horns 2 m apart, metal screen with a window, 0.5 to 2 GHz and 3 to 8 GHz, polynomial fit of dB against GHz. Quote: "the lumber and plywood specimens were tested in both a wet and dry state." Only wood was soaked; no wet block or concrete in that report. Dry block CB1 (203 mm), my evaluation: 8.2 dB at 0.5, 11.5 at 1.0, 10.9 at 1.6, 14.9 at 3.2, 14.8 dB at 4.8 GHz (measured fit; the 1.6, 3.2, 4.8 values match hard_villa_sources). 406 mm block (CB2): 13.2 at 0.5 and 17.8 at 1.6 GHz. The loss is not a straight line with thickness, so wall count is not the only driver.
- ARL-TR-4784, Nguyen, SIRE radar [part: sections 1 to 2, 4 to 5 (pp. 1 to 11, 46 to 53)]. Method: 16 Vivaldi receivers, 2 horns, impulse, 6 dB band 300 to 1900 MHz, 1024 pulses averaged per record, 12-bit ADC, GPS-tracked truck, side-looking range 8 to 34 m. Quote: "the transmitting TEM horn antenna ... reduces the gain of the lower frequency band under 1.5 GHz." Result: the image "clearly shows the outline of the building as well as its internal structure" (barracks, two paths). It gives no wall loss, no transmit power and no dB gain, so it shows that a low band images a building from a truck. It does not give the dB gain, and it is not a walking device.
- Li, Piechocki, Woodbridge, Tang, Chetty, passive WiFi radar with a stand-alone access point [part: intro, sections V to VII; I skipped the maths of section IV]. 2.4 GHz, 16 cm brick and plasterboard wall, room 4.3 m x 4.6 m, Yagi antennas, USRP. Result: Doppler of breathing and walking seen through the wall, error rates worse beyond 2 m in idle (beacon only) mode. It detects movers only; no static wall was imaged. Quote: "the received power is reduced due to the longer signal path and weaker reflections from wall."

## Which assumptions transfer to our villa
| Assumption | Verdict |
|---|---|
| NIST dry block numbers describe a damp UAE villa block wall | Unknown. Only the 9 percent brick row below is damp data, and it is solid brick. |
| Loss falls with frequency, so a lower band helps | Holds for dry block, weakly: 14.9 to 11.5 to 8.2 dB at 3.2, 1.0, 0.5 GHz. The curve is flat from 1.0 to 3.2 GHz (11.5 to 14.9). |
| Moisture loss also falls with frequency | Fails in the one model I found (below): ohmic loss in dB does not depend on frequency. |
| SIRE-type low band works through villa walls | Unknown. Shown on a barracks from a truck with 1024 averages; no dB given. |
| Passive WiFi radar sees our static walls | Fails as published (movers only). Our own `sim/wifi_inside.py` uses the direct path as phase reference, which the UCL system also needs (a reference antenna on the router). |
| A ray over the garden wall reaches the interior | Holds for 76 percent of targets with beam underside 2.9 m, 26 percent with 2.5 m (my calculation, below). |
| Coated windows are an easy way in | Fails: 23.6 to 26.3 dB mean, up to 50 dB, against 12 to 15 dB for block. |
| Position known to 5 mm over a long sum | Fails for phones (below). |

## Gain with arithmetic (3.2 GHz baseline, dry NIST block 14.9 dB per crossing; "damp" is +8 dB per crossing from the brief)
Baseline radar to an inner wall 5.4 m behind the facade (modelled): EIRP -30 dBm + Rx gain 6 dBi - FSPL(16.8 m image path, 3.2 GHz) 67.1 dB - reflection 7 dB (assumed) - 4 crossings x 14.9 = 59.6 dB = -157.7 dBm per tone. Three walls, two ways, is 6 crossings: 89.4 dB dry, 137.4 dB damp.

(a) Lower band, 6 crossings. Wall saving = 6 x (14.9 - L(f)): 1.0 GHz 20.4 dB, 0.5 GHz 40.2 dB. Antenna of fixed size: echo falls 20 log(3.2/f): 10.1 dB at 1.0, 16.1 dB at 0.5 GHz (modelled, same 45 cm panel). Legal tone power: TDRA mean limit is -60 dBm/MHz at 230 to 1000 MHz and -65 at 1000 to 1600 against -51.3 at 1600 to 3400; at duty 1/401 (-26 dB) a 1 uW tone gives -56 dBm/MHz, so power must drop about 4 dB (0.5 to 1.0 GHz) or 9 dB (1.0 to 1.6 GHz) (source: project file `power_budget`, TDRA V4.0 full text read there). Net: 1.0 GHz 20.4 - 10.1 - 4 = +6 dB; 0.5 GHz 40.2 - 16.1 - 4 = +20 dB (dry). Moisture: Sensors 26(9):2693 [summary, first 100,000 of 128,000 characters via fetch], solid ceramic brick, 1 to 6 GHz: permittivity 3.00 to 6.40 and conductivity 0.01 to 0.25 S/m from dry to 9 percent water. My ohmic arithmetic, alpha = sigma x eta / 2: dry 1.09 Np/m = 9.5 dB/m = 1.9 dB per 200 mm; wet 18.6 Np/m = 162 dB/m = 32 dB per 200 mm, with no frequency term. So a wet wall adds about 30 dB at any band, and dry-based savings shrink in relative terms. Estimate; that paper's values are "band-equivalent" and the brick is solid, not hollow block.

(b) Source inside the house, wall at 5.4 m, router 1 m in front of it (as `wifi_inside.py`), 5.25 GHz. Copy at 9.1 m: FSPL 66.0 dB. Pr = +20 dBm (router EIRP, assumed) + 6 - 66.0 - 7 - 2 crossings x 14.9 = -76.8 dBm. Against -157.7 dBm that is +80.9 dB. Per MHz: 20 MHz channel, -76.8 - 13.0 = -89.8 dBm/MHz while sending; radar mean per MHz -157.7 - 26.0 = -183.7. Difference +93.9 dB sending, about +74 dB when only beacons go out (assumed 1 percent duty, -20 dB; beacon every 100 TU is source, UCL paper). Of the +80.9, the wall count gives 2 x 14.9 = 29.8 dB and the power gives 50 dB. Base stations and digital TV: the source is outside, so the wave still crosses 4 times; the gain is power only. Example (estimate): 60 dBm EIRP at 1 km, FSPL 103.4 dB at 3.5 GHz, same reflection and 4 crossings: 60 + 6 - 103.4 - 7 - 59.6 = -104 dBm, +54 dB, but only if the tower sits in the mirror direction of the wall.

(c) Over the wall. Removing the garden wall removes 2 crossings: 2 x 14.9 = 29.8 dB dry, 2 x 22.9 = 45.8 dB damp. My knife-edge check (ITU-R P.526 form, 3.2 GHz, antenna 1 m behind the wall top, targets y 2 to 10 m, z 0.3 to 2.2 m, garden wall 2.5 m): antenna at 3.4 m clears the wall (0 dB); with a 3.0 m wall median 1.2 dB, 90th percentile 7.9 dB. The ray must also pass under the beam at y = 0: share of targets reachable, beam underside 2.9 m: 76 percent at 3.4 m, 41 percent at 3.8 m, 22 percent at 4.2 m; underside 2.5 m: 26, 14, 8 percent. A tilted ray off a vertical wall returns through the floor (dihedral), which I did not model; I assume -3 to -10 dB (estimate). Net +20 to +27 dB (29.8 minus the floor term, minus up to 8 dB diffraction) dry, +36 to +43 damp, for the reachable targets only. This may be why a high antenna "looked into the beam" in the simulation: a horizontal ray at 3.4 m hits the beam, not the wall. Not traced. Windows: glass costs 23.6 to 26.3 dB mean one way (Zhekov), so entering through a closed coated window loses 9 to 11 dB more than a block wall per crossing (26.3 - 14.9 = 11.4 worst mean).

(d) Longer sum. Gain = 10 log(T/T0): 10 s stare +6 dB, 25 s +10, 60 s +13.8, 250 s +20 (project file `power_budget`, modelled). +30 dB needs 1000 x T0, T0 = 40 pair-s: 40,000 pair-s / 16 parallel receivers = 2,500 s = 42 min per spot. Position error loses 2.0 dB at 5 mm rms, 7.8 dB at 10 mm (project file `effect_sizes`, modelled at 3.2 GHz). Phone-grade tracking drifts 0.06 to 0.54 percent for ARKit over 84 to 514 m (Kim et al. 2022, via project file `hardware_path`): over 20 m that is 1.2 to 10.8 cm, which is 1 to 9 times lambda/8 = 1.2 cm. So a long walking sum needs radar self-focusing on a wall echo; a stand-still sum needs none.

## One table
| Option | Gain in dB (arithmetic) | Resolution cost | Hardware cost | Legal unknown | What breaks it |
|---|---|---|---|---|---|
| (a) 0.5 GHz band | +20 dry (40.2 - 16.1 - 4); +6 at 1.0 GHz | Range cell c/2B: 0.3 m for 0.5 to 1.0 GHz, 0.21 m for 0.3 to 1.0 GHz, against 4.7 cm now (4.5 to 6.4 times worse); cross-range at 8 m, 21 m walk: 0.094 x 8 / 42 = 1.8 cm at 3.2 GHz, 0.6 m x 8 / 42 = 11 cm at 0.5 GHz | LibreVNA already covers it (in Kit A); antennas below 650 MHz not priced; est. USD 300 to 1,000 extra | TDRA -60 / -65 dBm/MHz mean below 1.6 GHz is lower than today; FCC 15.510 starts at 1990 MHz (project files); UAE rule for police unknown | Damp walls: moisture loss does not fall with frequency (about 30 dB at 9 percent); resolution too coarse for inner walls 10 to 20 cm thick |
| (b) Router or phone inside | +81 power (29.8 walls + 50 EIRP + 1 path - 0 other); +74 over beacons only | Delay resolution c/B = 1.9 m for a 160 MHz channel; router placed to 0.3 m (simulated) | One SDR receiver, about USD 500 to 2,700 (hardware_path) | Reading frames may fall under interception law: no source read. Receiving only, no new transmitter | Needs a router in the house and a phase reference; sees only mirrored walls (facing wall 0 dB, side walls -9 to -18 dB in `wifi_inside.json`); our own echoes are not helped; UCL result is movers only |
| (b2) Tower, DVB-T | +54 power only, if the tower lies in the mirror direction | Bandwidth 8 MHz gives 19 m (c/B), too coarse | Receiver as above | Receiving licensed bands: no source read | Still 4 crossings; no control of geometry or reference |
| (c) Over wall under the beam | +20 to +27 dry, +36 to +43 damp (29.8 or 45.8 - floor 3 to 10 - diffraction 0 to 8) | None in band; ray is tilted, so vertical resolution changes | Pole 3.4 m and tilt mount, est. USD 100 to 300 | Power and band unchanged; mast height rules unread | Only 26 to 76 percent of ground-floor targets lie under the beam; beam depth is an estimate (0.3 to 0.7 m); closed coated windows add 9 to 11 dB per crossing |
| (c2) Windows, doors | negative: glass 23.6 to 26.3 dB mean vs 14.9 | None | None | None | Low-E glass up to 50 dB; steel door 43 dB at 6.75 GHz (project file) |
| (d) Longer sum | +6 (10 s) to +20 (250 s); +30 = 42 min per spot | Loses the walking aperture: cross-range 0.094 x 8 / 0.9 = 0.83 m from the 45 cm panel | None | None | 21 spots x 42 min = 14.7 h; clock and thermal drift over 42 min unknown |

## Where it breaks
- The 30 dB goal is a two-way wall problem; only (c) removes crossings from our own signal, and only for part of the house.
- Damp wall loss is the largest unknown: 8 dB per crossing (brief) against about 30 dB (my brick calculation).
- Resolution and power move opposite ways: low band gains dB and loses 4.5 times or more in range cell.
- Our problem 1 is stronger clutter (up to 40 dB over the wall echo), not only noise. Passive WiFi work says the same: "limited by SIR, not SNR" (Chetty 2012, [summary]). More signal does not remove that.

## Test for tonight (Sionna, villa B, one fixed spot, same walls; I did not run it)
Inputs: walker spot at x of the first inner facing wall, y = -3 m. Run A: antenna z = 1.3 m (today). Run B: z = 3.4 m, pitched down 20 degrees, garden wall 2.5 m, beam underside 2.9 m. Also Run C: beam underside 2.5 m. Read the path table: power of the path "garden gap, house wall, floor bounce, inner wall" against the beam echo, both before noise.
Pass: B raises the inner-wall echo by 20 dB or more over A, and the beam echo stays at least 10 dB under it. Fail: gain under 10 dB, or the beam echo is above the wall echo. If B passes only in run B and not C, the beam depth decides it and a drawing is needed first.
Same night, cheaper: rerun `sim/wifi_inside.py` with the facing wall at 15 dB loss and the garden wall at 30 dB (damp). Pass: router error stays at or under 0.5 m and the facing wall stays found; fail: wall lost.
My script for the geometry numbers: /tmp/claude-1000/s/314614984985/scratchpad/papers/2_weak_signal/geo.py (numpy, under 1 s).

## Sources
- Zhekov et al. 2018, https://vbn.aau.dk/ws/files/287592036/mat_attenuation_VBN.pdf [full]
- NIST IR 6055, https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf [part]
- ARL-TR-4784, https://www.govinfo.gov/content/pkg/GOVPUB-D101-PURL-LPS126046/pdf/GOVPUB-D101-PURL-LPS126046.pdf [part]
- Li et al., passive WiFi radar, https://discovery.ucl.ac.uk/id/eprint/10103371/ [part]
- Sensors 26(9):2693, https://www.mdpi.com/1424-8220/26/9/2693 [summary, fetch]
- Chinese search: Gao Power Laser Part Beams (hplpb.com.cn/article/id/1373) [summary of the abstract]: brick and reinforced concrete walls 0.342 to 0.699 dB/cm narrowband, 0.134 to 0.183 dB/cm UWB; steel-mesh concrete 65 cm, 29 to 46 dB. No moisture data. Authors not read.
- Chetty, Smith, Woodbridge, IEEE TGRS 50(4) 2012 [summary]
- Project files: power_budget_2026-12-14.md, hardware_path_2026-12-16.md, hard_villa_sources_2026-12-16.md, effect_sizes_2026-12-16.md, `sim/wifi_inside.py`, results/oneside/wifi_inside.json, audit/04_link-budget-regulation.md (TDRA, EN 302 066, FCC figures taken from there, not re-read).

## Links I could not open
- https://trepo.tuni.fi/bitstream/10024/129666/1/Impact_of_Concrete_Moisture_on_Radio_Propagation_2019.pdf (server returned "Resource not found"): measured concrete moisture against radio loss; needed for damp block.
- https://apps.dtic.mil/sti/pdfs/ADA522101.pdf and ADA496571.pdf (1.4 KB error page): other SIRE papers, may hold power and wall data.
- Chetty et al. 2012 full text (only the abstract via search): standoff and wall numbers.
