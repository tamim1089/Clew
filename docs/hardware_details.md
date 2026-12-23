# Hardware: older details (desk tests, permit, radio figures)

**The shopping list is [hardware.md](hardware.md). Where a price, a quantity or a design figure here differs from it, hardware.md counts.** This page was written on 22 and 23 December, for one man and 1.6 to 4.4 GHz.

**What to buy, in order.** (0) Nothing yet. First score the wall rule in the simulator on three houses it has never seen (G501, G504, G505): on the one other house tried so far, G503, its lines lay on 18 % of the inner walls, probably by luck, and 73 % of them were wrong (simulated, older scan). A side of a new house passes with 30 % or more of its walls shown, 30 % or less of the lines wrong, and under 5 m still drawn when the same house is simulated without inner walls. If none passes, the radios below have nothing to draw and the order waits. (1) If it passes: step A, about USD 1,645 (two radios USD 1,080, six attenuators, two dividers, five cables, USD 75 shipping; Nuand's shipping and duties on top). All that must be true is that you accept it may fail on the desk; it uses cables only, so no permit. The dividers are due 24 December. (2) For the wall test: two AN220207 antennas, USD 127 with shipping, and one cable of about 10 m (not priced). First the desk tests must pass ([how to run them](desk_test.md)), TDRA must have granted a temporary permit, and TDRA must have said our bare radio boards may be used. (3) The rest of step B: a third antenna (USD 49), AED 805 of poles and a second computer (not priced), only after the wall test. The two position receivers with their antennas (USD 740) are off the list for walls: a tape on the ground does the job (simulated, see "How still and how exact"). If house plus garden wall is 20 dB or less, a sitting person is not ruled out; at 20 to 22, only a walking one; over 22, buy it for walls only and spend nothing on hearing people. A pass here is not a sign that people can be found: the walking test failed (point 5 below). (4) A second unit, about USD 816 and one pole: only after the first has drawn a real wall.

## In five lines

1. **Order nothing until the wall rule passes on a new simulated house.** Then order first: two Nuand bladeRF 2.0 micro xA4 radios with six attenuators, two dividers and five cables, about USD 1,645 before Nuand's shipping and duties; the dividers are out of stock until 24 December.
2. **Prove on a desk before buying anything else** that the two radios stay in step and are quiet enough to hear a very weak echo. In numbers: the two radios, each on its own clock, step together through 320 MHz in under a tenth of a second, hold each tone's phase to 10 degrees from 1.6 to 4.4 GHz, and find a planted line at -145 dBm, as weak as a sitting person, under a main signal at -55 dBm. That shows the radios are quiet enough to try, only after the wall test; it does not show a person can be found.
3. **Do not buy yet:** bigger radios, antennas, poles, position receivers, the analyser or drones.
4. **It can not do:** see through poured concrete or metal-lined walls, or tell whether a door is open or shut.
5. **Nothing here shows a person can be found:** our own walking test failed tonight (an adult caught in 2 of 16 tries from 6 m, none of 16 from 2.8 m, and a passer-by in the street set it off; calculated, [journey.md](debate/agents/ant/journey.md)). Nobody has published it through two walls at 27 m, it still needs a real wall and a permit to transmit, and on some plots a neighbour's house stands where the 20 m spot would be.

Checked 22 December 2026. Nothing was bought and nothing here was measured by us. "Opened" prices were read on the linked page today.

## The wall number, if people are ever tried

**House wall plus garden wall, one way, at 2.4 GHz: 20 dB or less for a sitting person, 22 dB or less for a walking one** (calculated: 25 mW, 2.8 m pole or 1.2 m tripod, both looking through the garden wall; [workings](debate/agents/finch/people_gap.md)). Our walking test failed tonight ([journey.md](debate/agents/ant/journey.md), calculated), so nothing here says a person can be found. A pass only means a person is not ruled out.

- **Skip the free phone test; it cannot decide this.** A phone and laptop are good to about 6 dB on that sum (estimate), so it says go at 14 or under, no at 26 or over, and nothing in between. Published 20 cm block walls put two walls at 13 to 26 dB, almost all in between.
- **The test that would decide it uses one of the two radios and two of the AN220207 antennas:** the radio sends through one antenna, receives through the other on the far side of the wall, and repeats this in open air at the same distance, through the house wall and then the garden wall. The [sweep program](../tools/radio/sweep.py) stores strength per tone; average the tones from 2.40 to 2.48 GHz, subtract, and add the two walls. The program has never run on a real radio, and it does not do the average or the subtraction yet.
- **About 1 dB is our aim, not shown.** The radio takes away the phone's handling error (up to 10 dB). Paths around and over the wall remain; separating them needs the wide sweep and analysis code we have not written.
- **The permit:** a temporary spectrum authorization from TDRA (1 to 90 days, AED 100 to apply plus a frequency fee, 9 working days), because it transmits from antennas. Put the approved-device question in the same request ("Asking for the permit" below).

## Step A: order this and nothing else

| part, number | qty | price each | weight | shop |
|---|---|---|---|---|
| Software radio, Nuand bladeRF 2.0 micro xA4 | 2 | USD 540 opened | 363 g | [Nuand](https://www.nuand.com/product/bladerf-xa4/) |
| 30 dB attenuator, Mini-Circuits VAT-30A+ | 6 | USD 25.28 opened | not on page | [DigiKey](https://www.digikey.com/en/products/detail/mini-circuits/VAT-30A/19186461) |
| Divider, used once to split and once to add, Mini-Circuits ZFRSC-123-S+ | 2 | USD 126.74 opened, none in stock, 10 due 24 Dec | not on page | [DigiKey](https://www.digikey.com/en/products/detail/mini-circuits/ZFRSC-123-S/16682673) |
| Cable 1 m SMA to SMA, Molex 0732305316 | 5 | USD 17.00 opened | not on page | [DigiKey](https://www.digikey.com/en/products/detail/molex/0732305316/15291714) |
| Laptop with two USB 3 ports | 1 | own one | | |

**About USD 1,645**, with one DigiKey shipment (USD 75, [opened](https://www.digikey.com/en/help-support/delivery-information/international-shipping-rates?country=AE)).

Two cheap radios beat one good one here because the plan uses two boxes with two clocks, which one radio cannot test. The bladeRF publishes no noise figure, which is why the desk test runs at street signal levels. A [B210](https://www.ettus.com/all-products/ub210-kit/) is USD 2,483 (board only, maker page, opened 23 December). With the other step A parts, one first would cost USD 3,048 and test one box only; two cost USD 5,531. If the cheap pair fails and two B210 are then needed, we lose about USD 1,080 against buying them first; if it passes we save about USD 3,900.

## The desk tests

**Test 0, hopping.** Both radios step together through seven pieces of about 50 MHz, 100 times. The two line up their steps from the received signal only, because in the field they share no laptop. Pass: one round under 100 ms, and each tone's phase steady to 10 degrees rms after correction by the cable reference (the same line as test 0b; we had asked 3). The timing is the part likely to fail. The radio's library can store hop settings; no time is published.

**Test 0b, the wall sweep.** Time one full sweep: half a second or less lets a light pole sway. One radio alone, as a wall unit works: port 1 sends and a cable copy goes back to its second receive port. Sweep 1.6 to 4.4 GHz in steps of 3.7 MHz (757 tones, about 50 pieces of 56 MHz; [the program](../tools/radio/sweep.py), never run on a real radio, uses 28 MHz pieces unless told otherwise), 20 times. Pass: after correction by the cable copy, each tone's phase stays within 10 degrees rms from sweep to sweep. Write down how long one sweep takes. We found neither number published for this board. The 10 degrees comes from faults put into simulated scans (debate/agents/bat/shake_far.md, last section; walls only, west scan 18.4 m and front 9.1 m drawn): 10 degrees adds 1.1 m of false wall on the west and 0.3 m on the front, 15 degrees adds 4.9 m on the west, 20 degrees 42 m.

**Do the parts reach 4.4 GHz?** Radio 47 MHz to 6 GHz ([Nuand](https://www.nuand.com/product/bladerf-xa4/)), attenuators 0 to 6 GHz ([DigiKey](https://www.digikey.com/en/products/detail/mini-circuits/VAT-30A/19186461)), dividers 0 to 12 GHz (maker's sheet, seen as a search summary). The cable's shop page gives no frequency, only that it is RG-316; tests 0b and 1 run through it, so a bad cable shows there. No part of step A changes.

**What the program does today** ([sweep.py](../tools/radio/sweep.py), `--planted 72` or `90`; made-up radio only): it marks the planted line 7.6 Hz away, not 0.3 Hz, and finds its distance over 2.00 to 2.63 GHz. That is easier than the test below, because the radio's own phase noise is smaller 7.6 Hz out than 0.3 Hz out. A pass there does not pass the test below.

**Test 1, the planted line.** Sender port 1 is split: one cable to the listener's second port (reference, about -40 dBm), one to its first port (main signal). Sender port 2 plants a tone 0.3 Hz higher into the main path through the second divider. Set levels with the attenuators and the radio's own gain. Listen 30 s, at 1.7, 2.4, 3.5 and 4.3 GHz. "Seen" means 10 dB over the noise around it.

| run | main signal | planted line | it means, if seen |
|---|---|---|---|
| 72 step | -73 dBm | -145 dBm | quiet enough to try where the plot beside is empty, after the wall test |
| 90 step | -55 dBm | -145 dBm | quiet enough to try from the street, after the wall test |

Two controls, and the line must vanish in both: port 2 switched off; port 2 still sending but its cable unscrewed at the divider.

The line at -145 dBm is calculated to stand about 36 dB over the noise of an 8 dB noise figure, so a miss points to the radios or the method.

| what happened | what it means |
|---|---|
| the line stays in either control | it is leaking across: fix the set-up first |
| seen in both steps | pass |
| seen at 72, not at 90 | quiet enough only where the plot beside is empty; still try nothing before the wall test |
| seen in neither, but seen with everything 30 dB louder | the bladeRF is too noisy: use B210 |
| seen in neither, loud or quiet | clocks or method: one try with two B210, then drop people |

## Limits

- Poured concrete and metal-lined walls hide what is behind them. Doors open or shut cannot be told apart.
- A police radio keyed 2 m from an antenna could swamp the receiver: about 14 dB over the B210's maximum input (calculated, 1 W near 400 MHz). It needs a filter. bladeRF not checked.
- **The order stays at 1.6 to 4.4 GHz.** On the aimed scans of G502 it draws what the full 1.6 to 4.8 GHz draws: 0.35 of the walls from the west with 0.21 of the lines wrong, 0.30 from the street with 0.23 wrong (simulated, one house; debate/claude_buy_band.txt). 2.0 to 4.4 GHz scores the same there but fell from 0.18 to 0.09 on G503 (older scan), so we keep the wider band. Half the band is unsteady: 1.6 to 3.2 GHz is good from the street (0.42 shown, 0.21 wrong) and bad from the west (0.39 shown, 0.59 wrong; debate/agents/lynx/now_out.txt). The licence-free band at 2.4 GHz draws no useful walls.
- **16 stops per side do nearly as well as 32 to 40, but only with about 35 listening places on a bar at each stop:** 0.30 from the west (0.17 wrong) and 0.33 from the street (0.22 wrong), same scans and band (simulated). With two antennas it takes a stop every 10 cm and a walk at each height, see above.
- **Sending over 1.6 to 4.4 GHz needs a permit.** It crosses bands used by mobile phones, Wi-Fi, satellite navigation near 1.6 GHz, air traffic radar near 2.8 GHz and aircraft radio altimeters at 4.2 to 4.4 GHz ([ITU-R M.2059](https://www.itu.int/dms_pubrec/itu-r/rec/m/R-REC-M.2059-0-201402-I!!PDF-E.pdf), search summary). The UAE level for ordinary wideband devices is -85 dBm per MHz from 1.6 to 2.7 GHz and -70 to -80 above ([TDRA rules v5.0](https://tdra.gov.ae/-/media/About/regulations-and-ruling/EN/UWB-and-SRD-Regulations-50.ashx), article 4.2); our 20 dBm spread over 2,800 MHz is about -15, some 70 dB over (calculated). The wall radar class (4.5) is for use against the wall. Article 3.3 lets one apply to exceed the limits. Stopping at 4.0 GHz stays out of the altimeter band.
- Taking a swaying pole out needs 320 MHz unbroken between 1.3 and 4.0 GHz, outside the licence-free 2.4 GHz band, so it needs a permit.
- From the street alone, at most 21 to 46 % of the inside wall length faces the unit with block inner walls; with a second unit on one side, at most 43 to 81 % (calculated from house plans). What the rule finds is less: 30 % and 18 % on the two houses tried from the street (simulated). The job needs two units.

## Step B: not a shopping list yet

It will be revised after tests 0 and 1. As it stands:

| part, number | qty | price each | weight | shop |
|---|---|---|---|---|
| Wideband antenna, Sevskiy AN220207-001, flat board 27 x 21 cm, 8 to 11 dBi above 1.5 GHz | 3 | USD 48.99 opened, plus 29 shipping | 200 g | [DigiKey](https://www.digikey.com/en/products/detail/sevskiy-gmbh/AN220207-001/22577397), [maker sheet](https://docs.sevskiy.com/datasheets/download.php?file=AN220207-001.pdf) |
| **Not needed for walls.** Position receiver, SparkFun ZED-F9P SMA breakout | 0 (was 2) | USD 259.95 opened | 6.8 g | [SparkFun](https://www.sparkfun.com/sparkfun-gps-rtk-sma-breakout-zed-f9p-qwiic.html) |
| **Not needed for walls.** Position antenna, SparkFun GPS-15192 | 0 (was 2) | USD 109.95 opened | 175 g | [SparkFun](https://www.sparkfun.com/gnss-multi-band-magnetic-mount-antenna-5m-sma.html) |
| Pole, Manfrotto 1004BAC, up to 3.66 m. For walls it may sway if a sweep takes half a second; for people it must be guyed: see below | 2 | AED 402.45 opened, before VAT | 2.15 kg | [Thomann UAE](https://www.thomann.ae/manfrotto_1004bac_124366_cm_black.htm) |
| Crossbar for the top of the pole, wood or plastic, about 60 cm, to hold two antennas side by side 30 cm apart (each board is 27 cm wide) | 2 | not priced | | any hardware shop |
| Second computer with USB 3 (two boxes 5 to 20 m apart need one each) | 1 | not priced | | |
| Tape and laser metre | 1 each | not confirmed | | any |

**How still and how exact the antennas must be (walls only, simulated, G502 from 20 m).** [line_up.py](../sim/line_up.py) lines every sweep up on the echo of the house's own front, which follows a move of the antennas at one stop to about 0.6 mm (against the true distance it is about 2 mm off, within 10 mm in 95 of 100 sweeps, [checked twice](debate/audit/result_R15.txt); noise of a 1 microwatt radio). With that done:
- the distance to the house may be wrong by 10 cm at every stop, or drift by half a metre over the walk (the middle distance still has to be taped, see below);
- a light pole may sway 45 mm rms toward the house, if one sweep takes half a second or less. With a sweep of 2 seconds even 16 mm of sway fails on the west side (0.39 to 0.49 of the lines wrong);
- the place along the house may be wrong by 10 cm, so a tape on the ground is enough;
- stand still for each sweep. Moving 30 cm during one breaks the west picture (0.49 to 0.61 wrong); up to 12 cm changes little, but single tries miss our limit ([walking](debate/claude_walk_sweep.txt)).

All of it at once, with 10 cm along the house: west 0.34 to 0.39 of the walls shown and 0.15 to 0.26 of the lines wrong, street 0.24 to 0.37 and 0.18 to 0.22 (ten tries a side), against 0.35 and 0.21, 0.30 and 0.23 with no errors. 19 of the 20 tries stay inside our limits (at least 0.9 of the walls, at most 0.05 more wrong); one street try shows 0.24. Without the lining-up it falls apart: 0.09 to 0.32 shown and up to 0.65 wrong. **Tell the program the height you meant (2.3 or 2.8 m), not a measured one:** it groups antennas by height to the centimetre, and a 1 cm height error breaks the groups and puts the west lines at up to 0.35 wrong. The errors went in as one shift of the whole echo, which is what the lining-up removes. For a wall that faces the man that is nearly exact (3 mm left over from a 10 cm error at 10 degrees to the side, calculated); echoes from far to the side are not tested. Also not in this test: a second house, a random phase each time the radio changes frequency (the cable loop of test 0b has to catch that), and walking during a sweep, which was only tested alone. For hearing people the pole must still sway under 5 mm rms. ([distance](debate/claude_depth_shake.txt), [sway](debate/claude_sway_in_sweep.txt), [all at once](debate/claude_field_shake_rows.txt), [with height errors](debate/claude_field_shake.txt), [ruler](debate/claude_face_ruler.txt))

**The whole plan with only two antennas per man (walls, simulated, same house).** Two antennas side by side, about 30 cm apart. The man walks along the house with them at 2.3 m, raises the pole and walks back at 2.8 m, stopping every 10 cm along a tape for half a second. He has to go twice because the program tells the floor by comparing the two heights. One antenna at 2.3 m and the other at 2.8 m gives a single middle height: the walls still show, but every line comes back as "floor not known" ([floor count](debate/claude_pole_floors.txt)).

With the pole swaying 45 mm, 10 cm off toward the house and 2 cm along it at every stop (five tries a side):

| | ground floor walls shown | upstairs walls shown | lines wrong, both floors |
|---|---|---|---|
| west | 0.46 to 0.61 (full scan 0.56) | 0.16 to 0.19 (0.17) | 0.27 to 0.31 (0.21) |
| street | 0.38 to 0.48 (0.48) | 0.14 to 0.28 (0.00) | 0.17 to 0.21 (0.23) |

The floor is known for at least 96 % of the lines. The west side misses our limit of 0.26 wrong in every try, and on its ground floor alone 0.41 to 0.49 of the lines are wrong. On the street the ground floor drops to 0.38 and 0.39 in two of the five tries. Upstairs from the street shows more than the full scan did; don't count on that before a second house shows it too. Stops every 5 cm are no better. Every 20 cm, held still, gives 0.33 wrong on the west. The "full scan" has about 35 listening places at each stop. At 10 cm the west side is about 250 stops for both walks and the street about 316; at 3 seconds a stop (assumed) that is 12 to 16 minutes a side. Not in the simulation: how strongly the two antennas hear each other at 30 cm, and errors in their height. The pairs taken from the stored scan sit 2.5 to 42 cm apart (middle 18 to 20 cm) and stand in for the 30 cm, because at 22 m the echo follows the halfway point. The third antenna of each unit is for people and for measuring sway. The "16 stops per side" further down needs the bar with 35 places and does not hold for this pole. ([there and back, with all errors](debate/claude_there_and_back.txt), [one low, one high](debate/claude_one_pole.txt), [the same with errors](debate/claude_field_plan.txt))

**Buy antennas with at least 20 dB front to back,** or houses behind the radar fold into the picture (calculated, debate/agents/lynx/radio.md); we have not checked this figure for the AN220207. **Tape the distances to the house outline to 5 cm:** a distance 5 cm wrong either way, or 20 cm too short, changed nothing, and 20 cm too long made 49 to 67 % of the drawn lines wrong (simulated, one house, nothing between 5 and 20 cm tried, debate/agents/lynx/redo_runs.txt).

**Antennas over 1.6 to 4.4 GHz:** the AN220207 covers it at about 8.5 to 11 dBi (read off the [maker's plot](https://docs.sevskiy.com/datasheets/download.php?file=AN220207-001.pdf)). That is enough for walls, which were simulated with 8 dBi. We found none with 14 dBi over the whole band; the nearest seen, an [L-com dish](https://www.l-com.com/1710-4200-MHz-17-dBi-Gain-Mesh-Parabolic-2x2-MIMO-Dish-Antenna-2-x-Type-N-Female-Connector-HG-1742DP-17EG-NF) (17 dBi, USD 297.99 opened, back order), covers only 1.7 to 4.2 GHz.

About USD 176 plus AED 805, plus the second computer (USD 916 before the position receivers came off). The third antenna replaces the 2.4 GHz panel, which cannot carry the 320 MHz sway measurement. The people sums assumed 12 to 14 dBi and this antenna has 8 to 11 dBi; they were not redone. Any later try for people would need a tripod or a guyed pole.

**Only if tests 2 and 3 below are unclear,** an analyser to measure the walls up close:

| part, number | qty | price each | weight | shop |
|---|---|---|---|---|
| Analyser, LibreVNA 2.0 with calibration kit and 2 short cables | 1 | EUR 1,049.92 opened, sale to 27 Dec | not on page | [sdrstore](https://www.sdrstore.eu/test-and-measurement/spectrum-analyzer/librevna-2-0-100khz6ghz-usb-vector-network-analyzer-full-2port-vna-with-calibration-kit/) (bare unit USD 529 on [Tindie](https://www.tindie.com/products/ryanyu/librevna/), no UAE shipping rate) |
| Amplifier for the analyser's receive side, Nooelec LaNA WB, 0.3 to 8 GHz | 1 | USD 64.95 opened | not on page | [Nooelec](https://www.nooelec.com/store/lana-wb.html) |

**The second unit** (its radio is in step A): 3 antennas, 4 cables, 1 divider, one DigiKey shipment, about USD 446 (USD 816 with a position receiver, not needed for walls), plus 1 pole at AED 402.45.

## Tests against a real wall (step B)

Needs written permission to transmit. [The predictions, written before any reading](debate/agents/seal/one_day.md): what each row should read, and what would prove us wrong.

| # | what | go on | stop |
|---|---|---|---|
| 2 | the wall test above on the house wall | loss 6 to 15 dB | house plus garden over 20 dB: no sitting person |
| 3 | the same through the garden wall | sum with row 2: 20 dB or less | over 20 dB: going above the garden wall helps only about 10 dB, at 6 m (simulated) |
| 4 | 20 m out, pole 2.8 m, house wall ahead, a second wall behind it, then without | second wall 10 dB over the look without it, within 35 cm of the tape (pass line: our own choice) | not seen: no rooms from 20 m |
| 5 | walk 10 points marked along a tape; put the pole back twice | 5 cm or better along the tape; wall distance repeats within 2 cm (pass line: our own choice) | worse than 10 cm, or 3 cm |
| 6 | a person still, 5 m inside, 2 minutes, then empty 2 minutes; two boxes on two computers | breathing line 10 dB over the empty run | no line, or one in the empty run |

## Law

Sending radio from 20 m into a house, and flying, both need permits in the UAE. The wall radar class in the [TDRA rules](https://tdra.gov.ae/-/media/About/regulations-and-ruling/EN/UWB-and-SRD-Regulations-50.ashx) is for use against the wall (about 1 m) and not from aircraft; at 20 m the only level we found is 25 mW at 2.4 GHz. Drones need [GCAA](https://www.gcaa.gov.ae/en/uas-registration) operating permission. Plan this as police or rescue use with permission, and ask before the first transmission outdoors. Whether customs holds radio parts was not checked.

### Asking for the permit

Read on TDRA's own pages on 23 December 2026. Nobody was contacted.

- **Which permission:** not found: an experimental, research or police licence. The nearest is a **temporary spectrum authorization**, 1 to 90 days ([TDRA brochure](https://tdra.gov.ae/-/media/TDRA-Media/Brochures/English/HOW-TO-APPLY-FOR-SPECTRUM-AUTHORIZATION.ashx), old, still under the name TRA). "Technology trials", at AED 500 a day, is written for demonstrating new technology, such as at exhibitions ([fees regulation 4.0](https://tdra.gov.ae/-/media/0284891C230E4576950B1055FC674E21.ashx), note 26).
- **Who and how:** online with a UAE Pass login, as individual, business or government ([wireless permits service](https://tdra.gov.ae/en/Services/issuance-of-wireless-permits)). The older brochure asks for a signed, printed form and a company letter. It also says no band in the UAE is licence-free.
- **What the form asks:** field list not found (it is behind the login). The permit sets power, bandwidth, place, number of devices, user and dates (brochure). The service page says a TDRA-approved wireless device must be available; our bare radio boards may not be one, and [type approval](https://tdra.gov.ae/-/media/TDRA-Media/Resources/Resources-2025/TDRA-Service-Manual---EN---16-Oct-2025.ashx) is for registered equipment suppliers. Ask TDRA about this first.
- **Cost:** AED 100 per application, plus the yearly frequency fee times days/365, at least AED 100 (fees regulation 4.0, note 3). The yearly fee for a 2.8 GHz sweep like ours: not found.
- **Time:** 9 working days on the [service manual](https://tdra.gov.ae/-/media/TDRA-Media/Resources/Resources-2025/TDRA-Service-Manual---EN---16-Oct-2025.ashx) (16 October 2025, p. 15); "1 day to 4 weeks" in the brochure. Security clearance may add to it.
- **The sentence to send:** "How do we get a temporary permit to test a small low-power radio at one house, sending from 1.6 to 4.2 GHz but never in 1710-1785, 1805-1880, 1920-2200, 2300-2400, 2496-2900 or 3300-3800 MHz, knowing this is still a special permit because it is above the ordinary wideband limit, and may we use radio boards that are not type approved?"
- **What leaving those bands out costs:** fewer walls shown, 0.35 to 0.27 of the true wall places on the west side and 0.30 to 0.26 on the front (simulated, debate/agents/lynx/holes.md).
- **Limits of that:** one practice house; the gaps must be filled by calculation, or the picture is junk; the filling has never been tried on a real radio and is not in the sweep program. The program skips the bands with `--permit-bands` (made-up radio only; what spills out while the radio retunes is not measured).
- **The pole:** 400 MHz unbroken is left at 2.9 to 3.3 GHz and again at 3.8 to 4.2, so the sway measurement still has its 320 MHz (not rerun on these bands alone).
- Not found in: the brochure, the two fees regulations (2.0 and 4.0), the service manual, the wireless permits page, the UWB and SRD rules, and searches of tdra.gov.ae. TDRA's spectrum services page returned "not found" (404).

## Optional: the free phone test

Not worth half an hour as a gate, and at 30 spots per wall it takes over an hour. It needs a phone and a Linux laptop. It can only catch a hopeless pair of walls (a sum of 26 dB or more).

1. On the phone, turn on the hotspot and set it to the 2.4 GHz band.
2. Join it from the laptop. Type `iw dev` and note the name after `Interface` (for example `wlp0s20f3`).
3. Pick a house wall with no door or window within 3 m. Put the phone 1 m from it on one side and the laptop 1 m from it on the other, both on chairs.
4. Run this and write down the middle value of the ten (put your own name for `wlp0s20f3`):
   `for i in $(seq 10); do iw dev wlp0s20f3 link | grep signal; sleep 1; done`
5. In open air, set phone and laptop the same distance apart as they were (2 m plus the wall's thickness), held the same way, and run it again.
6. The wall's loss is the open air number minus the wall number. For example -40 and -52 is a loss of 12 dB.
7. Do this at 30 spots along the house wall, then 30 along the garden wall, each spot with its own open air reading, phone and laptop held the same way every time. If the laptop drops the hotspot, write "lost".

| spot | house: open air | house: wall | house: loss | garden: open air | garden: wall | garden: loss |
|---|---|---|---|---|---|---|
| 1 | | | | | | |
| 2 | | | | | | |
| 3 | | | | | | |
| 4 | | | | | | |
| 5 | | | | | | |
| 6 | | | | | | |
| 7 | | | | | | |
| 8 | | | | | | |
| 9 | | | | | | |
| 10 | | | | | | |
| 11 | | | | | | |
| 12 | | | | | | |
| 13 | | | | | | |
| 14 | | | | | | |
| 15 | | | | | | |
| 16 | | | | | | |
| 17 | | | | | | |
| 18 | | | | | | |
| 19 | | | | | | |
| 20 | | | | | | |
| 21 | | | | | | |
| 22 | | | | | | |
| 23 | | | | | | |
| 24 | | | | | | |
| 25 | | | | | | |
| 26 | | | | | | |
| 27 | | | | | | |
| 28 | | | | | | |
| 29 | | | | | | |
| 30 | | | | | | |
| middle | | | | | | |

Add the two middle losses (house wall plus garden wall). 14 dB or less: go. 26 dB or more: no. Nothing in between.

## Later and reference

**What the radios must cope with if people are ever tried** (calculated, debate/agents/lynx/split.md; the walking test failed, so this is not a way to find anyone): in front of the house the wall mirrors a signal 90 dB over a sitting person; toward one end with an empty plot beyond, 72 dB; corner plot, one box per side, 65 dB.

**Width and hopping of the two radios:**

| what | bladeRF 2.0 micro xA4 | B210 |
|---|---|---|
| widest piece at once | 56 MHz ([maker](https://www.nuand.com/bladerf-2-0-micro/)); 122.88 MHz only in an overclocked mode that keeps 8 bits ([maker](https://www.nuand.com/2023-02-release-122-88mhz-bandwidth/)), too coarse for us | 56 MHz with one channel, 30.72 MHz with two ([sheet](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/7161/b200_b210_spec_sheet-3236990.pdf)) |
| time to change piece | maker's figures found only for the older bladeRF1: 0.13 ms with stored settings, about 4 ms without ([maker page](https://nuand.com/libbladeRF-doc/v2.5.0/tuning.html)); **none found for this board** | **none found from the maker**; users report about 1.5 ms for short hops and 170 ms for long ones (search summary only) |
| phase after changing piece | **not published** | **not published** |

The wall sweep of 2.8 GHz is about 50 pieces of 56 MHz (92 for a B210 with both receive ports). No time per hop is published for this board, so test 0b times it.

**Antenna row, if a unit gets more than one pair** (simulated in free space, debate/agents/people/far.md): listen antennas 12 cm apart, send antennas 48 cm apart, tapered tones. Not traced in a house.

**Drones** are left off this list: a man walks for walls and stands a tripod for people. They would be for walls only, later.
