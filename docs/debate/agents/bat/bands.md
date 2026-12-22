# Is there a better legal band than 2.4 GHz for hearing people? (Bat, calculated, nothing measured)

## Prediction, written before the run
863 to 870 MHz wins: the drawn blocks have no dip there and pass 15 dB more than at 2.44 GHz, and shake and breathing shrink together. 5.8 GHz loses in the walls. 433 MHz is too weak in power and time and cannot place anyone. What may spoil 868 MHz: 7 MHz of band cannot tell the outer wall from the person.

## Result, all calculated (`sim/lab/bat_bands.py`, drawn blocks of G501 to G508)
Person sitting behind the outer wall and one inner wall, unit 1 m out, one receiver, 120 s. Middle villa, with the range over the eight.

| | 433 MHz | 865-868 MHz | 869.4-869.65 MHz | 2400-2483.5 MHz | 5725-5875 MHz |
|---|---|---|---|---|---|
| Usage column (TDRA V5.0) | non-specific | non-specific | non-specific | radiodetermination | non-specific |
| Power and time | 10 mW e.r.p., 10 % (or 1 mW, no time limit: same energy) | 25 mW e.r.p., 1 % or listen first | 500 mW e.r.p., 10 % or listen first | 25 mW e.i.r.p. | 25 mW e.i.r.p. |
| Both walls, there and back | 12 dB (11-13) | 23 dB (18-51) | 23 dB (18-50) | 66 dB (44-107) | 64 dB (43-72) |
| Chest swing (3 mm end to end) | 0.027 rad | 0.054 rad | 0.055 rad | 0.154 rad | 0.365 rad |
| Body echo | assumed the same in all five; no source opened | | | | |
| Energy in 120 s | 0.2 J | 0.05 J | 9.8 J | 3 J | 3 J |
| Over today, receiver noise only | +66 dB | +47 dB | +70 dB | +25 dB (-18 to +39) | +27 dB |
| Shake to remove, half found, 0.1 mm | 43 dB | 54 dB | 54 dB | 52 dB (6 villas of 8; in 2 power is too low) | 56 dB |
| Same, 0.01 mm | 23 dB | 34 dB | 34 dB | 32 dB | 36 dB |
| Same, 9 in 10, 0.1 mm | 52 dB | 61 dB | 62 dB | 63 dB (6 of 8) | 63 dB (5 of 8) |
| Places a person to within (range cell) | 86 m | 50 m | 600 m | 1.8 m | 1.0 m |
| Antenna at 6 dBi, roughly | 35 cm | 18 cm | 18 cm | 6 cm | 3 cm |

The 2.4 GHz table also has a non-specific line at 10 mW; the 25 mW is the radiodetermination line.
"Non-specific short range device" is not defined in V5.0, and there is a separate radiodetermination category. So the four non-specific lines **may not cover a radar**. Only 2.4 GHz says radiodetermination (also 9.2, 10.5, 13.4, 17.1 and 24 GHz, not calculated here).

## Winner
**433 MHz, only for the answer "somebody is there".** It crosses both walls with 12 dB in place of 66, does not depend on which block was drawn, and needs about 9 dB less shake removal than 2.4 GHz (43 against 52).
My prediction (868 MHz) was wrong on the winner. It was right that the low bands pass the blocks and cannot tell the wall from the person.
Shake and breathing both scale with wavelength, so a low band gains on shake only through the walls, not through the wavelength.

## What would kill it
1. **It hears the neighbours.** An 86 m range cell holds the next houses, the street and the officers. With about 50 dB of spare power, a breathing person next door can pass the same threshold. It cannot say which house. This is the strongest objection and it is not calculated yet.
2. The regulator says a radar is not a non-specific short range device. Ask before buying.
3. Shake removal under 43 dB at 0.1 mm.
4. 433 MHz is crowded (keys, remotes, walkie talkies) and outdoor noise is higher than the 6 dB assumed.
5. A person's echo at 70 cm wavelength is weaker or swings more with posture than assumed.

So for a mark inside one room, no band here is better than 2.4 GHz. Cheapest test: a real block wall, a LibreVNA at 433, 868 and 2440 MHz, loss first, then one sitting person.

Not in the numbers: whether the block model holds at 433 MHz (I did not check it against measured data there), other radios in the band, leak between the two antennas, slant angles, damp beyond the outer wall figure, listen-before-talk rules that may allow more time (ETSI EN 300 220, not opened).

## 433 MHz as a helper: it hears the rhythm, the fine radio looks for it (Bat, calculated)
Prediction, written after seeing only the all-bodies table of `claude_rhythm_key.py` and before the rest: a person in our house is louder than a neighbour for depths up to 6 m but not at 10 m; the officer is louder than everyone inside; knowing the rhythm saves about 7 dB and takes sitting people behind one wall from about 1 in 5 to 3 in 5.
Kill line: dead if a breather 10 m inside is not at least 10 dB louder than a neighbour's breather at 10 m, or if nothing can be done about the officer, or if the rhythm adds less than 0.2 to the sitting share behind one wall.

### Result (`sim/lab/bat_rhythm.py`, all calculated; kill line not hit, on one assumption)
**1. Who is louder.** dB by which a breather in our house is louder than the other one, at depth 3 / 6 / 10 m. 6 dB a wall at 433 MHz, same body echo for all.

| Other breather | 3 m | 6 m | 10 m |
|---|---|---|---|
| neighbour 10 m, to the side or behind, antenna 10 dB weaker there | +42 | +26 | +12 |
| neighbour 20 m, same | +54 | +38 | +24 |
| neighbour 10 m, antenna rejects nothing | +22 | +6 | -8 |
| officer 0.7 m behind the unit | -16 | -32 | -46 |
| officer 10 m behind | +30 | +14 | 0 |
| officer 20 m behind | +42 | +26 | +12 |

- The 10 dB antenna rejection is assumed. Without it the 10 m depth fails the kill line.
- An officer beside the unit drowns the person with sway alone (2 mm: -7 to -37 dB). **Everyone stands 20 m back** (+21 to +51 dB); 10 m is enough up to 6 m depth.
- A neighbour straight ahead, beyond our house, was not calculated; more walls help, the antenna does not.
- **Two units on opposite sides** see +31 to -31 dB from front to back of a 12 m house. A neighbour 10 m behind one unit gives -15, one level with the middle gives 0, the same as a person inside. Facing alone moves a person by about 9 dB. So two units give "which half", not "inside or outside".

**2. What the rhythm saves.** Known rhythm, 4 best places, 720 cells: half found at summed echo 18 against 82, **6.5 dB**. Share found, 1.0 m and 8 receivers, today's detector, then rhythm known:

| | today | rhythm known | bodies |
|---|---|---|---|
| sitting, all | 0.61 | 0.84 | 107 |
| sitting behind one inner wall | 0.21 | 0.60 | 12 |
| lying, all | 0.25 | 0.58 | 108 |
| lying behind one inner wall | 0.03 | 0.16 | 14 |

Assumes the learned rhythm is 0.9 alike, and clocks of the two radios locked. False marks are not counted.
- **Two breathers:** rates 12 to 20 a minute fall within one 120 s frequency step for 12 in 100 pairs; with four breathers in range, a given one shares a rate 33 times in 100. Then one key holds two people and each gets less than the table says.
- **Fan:** a fan line is one more rhythm, and the fine radio would mark the fan. Reject by steadiness (breathing wanders, a motor does not). Not tested: our simulated breathing is a pure sine. A fan at the person's rate hides them.

**3. The rule book, its own words** (V5.0, article 4.1): "433.05 MHz - 434.79 MHz | Non-specific short range devices | 10 mW e.r.p | at most 10 % | EN 300 220-2". "The table below gives guidance on available frequency ranges and major usage conditions." It does not define "non-specific", and radiodetermination has its own lines with another standard (EN 300 440). Only TDRA can answer.

**Question for hex (to ask TDRA):** may a home-built radar that listens for breathing use 433.05 to 434.79 MHz at 10 mW under the non-specific short range device line of V5.0, or is radar allowed only on the radiodetermination lines?

## Fans and officers: the two holes (Bat)
Prediction, written before searching: a ceiling fan echoes 10 to 20 dB more than a breathing chest's moving part; its blade rate folds into the breathing band in some speeds as a thin line, with wobble the stronger term; it sits beside the breathing line in most houses and hides it in few. Small 433 MHz antennas give 6 to 15 dB front to back, so my 10 dB is at the top of what a handy antenna does, and a garden wall behind the officer makes it worse.
Kill line: false alarm in more than 1 in 10 empty houses with a fan on.

### Result (`sim/lab/bat_fan433.py`, calculated; no measured fan echo at 433 MHz found, two searches)
**Kill line: hit for a swinging fan or a blown curtain, not for a ceiling fan.**
Strongest line between 0.1 and 0.6 Hz, dB against the breathing line of a person at the same spot (chest 3 mm):

| Mover (assumed sizes) | 4 looks a second | 128 looks a second |
|---|---|---|
| ceiling fan 40 to 350 rpm, speed wandering 1 % | -16 to +19 | -61 to -89 |
| standing fan swinging every 10 s | +18 | +18 |
| curtain, 2 cm in a draught | +9 | +6 |
| fridge casing, 20 um at 48 Hz | -16 | none |

- **Look fast.** At 128 looks a second a ceiling fan has nothing in the breathing band: its lines sit at the shaft rate (1 Hz and up), 19 dB over the chest but beside it, not on it. The folding came from 4 looks. Wobble adds lines at the shaft rate only. 10 % sending time allows this (0.8 ms per look).
- **Swinging fan:** real lines at 0.2 and 0.3 Hz. They are an exact comb on 0.1 Hz, so reject a comb; a given breathing rate collides with a tooth about 1 time in 6. Curtain motion is irregular and looks like a rhythm; the fine radio can show it at a window, nothing else does. Neither cure is tested.
- Split air conditioner vanes are thin plastic, weak at 70 cm (estimate, not calculated).

**Officers.** A measured small antenna gives 12 dB front to back at 433 MHz (and 14 at 868): a 30 x 23 cm printed Yagi, 5.5 dBi (Bakirli, Selek, Secmen, Radioengineering 29(3), 2020, pages 1 to 4, 6, 8, 9 read; straight reflector only about 6 dB). Two of them give 24 dB. **That does not hold:** our own front wall reflects 433 MHz at -3 dB, so an officer behind the unit is also seen through the front of the antenna by way of the wall. Rejection falls to **7 to 9 dB** (G501 to G508, 20 m).
At 8 dB the breather inside is louder than an officer 20 m back by +30 / +14 / 0 dB at 3 / 6 / 10 m depth, and the breathing line stands +39 / +23 / +9 dB over the officer's sway. So 20 m works to 6 m depth and is marginal at 10 m. The garden wall behind the officer's side only helps if he stands beyond it.

## Telling a person from a swinging fan or a curtain (started 20:51)

Prediction, written before the run: a swinging fan is exactly periodic with strong overtones, so it is caught almost always (false person under 1 home in 20). A person is rarely called a machine at 8 minutes. The curtain is the weak side, because it has no period and only the lack of one clear line can reject it: I expect more than 1 curtain home in 10 to give a false person. Kill line: more than 1 in 10 homes with a swinging fan give a false person, or more than 1 in 10 real sitting people are thrown out.

Result (sim/lab/bat_machine.py, output machine.out; calculated, one echo in free space plus noise, 500 draws each). Breathing: frequency varies 20.8 +- 11.5 % breath to breath over 15 min in 65 subjects (Tobin 1988, abstract read: https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:3403474&resultType=core&format=json). That is far more than the several percent I was told to expect. Depth 4 to 12 mm, noise 12 to 30 dB (both assumed; how strong a person behind two walls is over the noise is not anchored). Three cues: how narrow the line is, how much of the band it holds, overtones. Weights fitted on a separate draw, cut set to lose 1 person in 10 there. Wolf's fan code has ceiling, louvre and curtain traces at 1.6 to 4.8 and 2.4 GHz, not a swinging fan at 433, so I used my own.

| Case | 2 minutes | 8 minutes |
|---|---|---|
| Real sitting person thrown out, all noise levels | 9 % | 9 % |
| Same, weak person (14 dB) | 24 % (and 9 % not heard) | 25 % |
| Swinging fan home gives a false person | 7 % | 0.6 % |
| Draught curtain home gives a false person | 42 % | 11 % |
| Person and swinging fan in one home: person reported | 7 % | 3 % |

Verdict: no cure. The fan alone is rejected, and my prediction held there. But a weak sitting person is thrown out 1 time in 4, over the kill line, and behind two walls weak is the likely case. With the fan running the person is reported 3 to 7 times in 100, because the one 86 m range cell adds both into one trace. I stop here: no second filter on this line. The curtain guess held (over 1 home in 10 at both lengths).

## Second try: the moves a fan never makes (20:55)

Question whose answer changes what we build: can a sitter be heard beside a running swinging fan at all? This is a case of hearing an odd event on top of a repeating noise; machine fault finding solves it by averaging or subtracting one turn (cited from memory, not opened). Here: take each look minus the look one swing earlier.
Three weakest claims so far, worst first: the noise level of a person behind two walls (assumed 12 to 30 dB); the fan model (one echo, 0.3 % period wander, assumed); breathing varies the same through a 2 minute look as over Tobin's 15 minutes.
Worked by hand before the run: a shift of 5 cm turns the echo by 0.9 rad, as large as the echo itself, so one shift is easy to see. A sitter shifts about 10 times an hour (row P6.1.4), so the chance of at least one is 28 % in 2 minutes, 74 % in 8, 92 % in 15. That is the ceiling. Prediction: the run comes within 10 points of it in the model. Kill line unchanged: over 1 in 10 fan homes give a false person, or over 1 in 10 real sitters are lost.

Result (sim/lab/bat_moves.py, moves.out; calculated, 150 draws each, cut set on separate fan-only draws to 5 %).

| Case, said "person" | 2 min | 8 min | 15 min |
|---|---|---|---|
| Swinging fan alone (false) | 11 % | 7 % | 8 % |
| Sitter beside the fan | 62 % | 80 % | 92 % |
| Fan and curtain, nobody (false) | 90 % | 96 % | 95 % |
| Curtain alone (false) | 93 % | 95 % | 98 % |

Against the earlier 3 to 7 % this finds the sitter beside the fan. It meets the kill line only at 15 minutes (8 % false, 8 % lost). 2 minutes and 8 minutes fail it. My worked number was too low at 2 minutes (28 % against 62 %): breathing does not repeat with the fan either, so it survives the subtraction.

The case against it: it hears anything that does not repeat with the fan. A curtain passes almost every time, and so would a cat, a car or an officer walking in the same wide cell. The fan in the model has one echo and a 0.3 % period wander, both assumed, so the clean subtraction may not happen at all. Verdict: not a cure. It is a "something besides the fan moved" light for a room known to hold no other mover. Check that settles it (needs hardware): 15 minute looks at a real swinging fan behind a wall, ten with the room empty and ten with a sitter. Dead if more than 1 empty run in 10 shows a burst or more than 1 sitter in 10 shows none.

Three rules: (1) a fan is rejected by its repeat (false person 0.6 % at 8 min), a curtain is not (11 %). (2) In one 86 m cell a fan hides the sitter (3 %) unless it is taken out first (80 % at 8 min). (3) A cue tried only against the machine I modelled says nothing about other movers (curtain 95 %).
