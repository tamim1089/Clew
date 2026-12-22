# Receive channels for the fine radar (read 2026-12-22, nothing bought)

Gain from n channels listening at once is 10 log n: 4 channels give 6.0 dB, 8 give 9.0 dB (calculated). So 6 dB needs 4 antenna channels, plus whatever channels are spent on a phase reference.

"page" = opened today. "summary" = seen only in a search result.

| Option | Price (USD) | Channels | Band | Noise figure | Catch | Source |
|---|---|---|---|---|---|---|
| Switch (SP8T board EV1HMC321) in front of one receiver | 183 (page) | 1 shared by 8 | DC to 8 GHz (summary) | adds about 2.3 dB loss at 6 GHz (summary) | keeps 0 of the 9 dB at the same listening time | digikey.com/en/products/detail/analog-devices-inc/EV1HMC321ALP4E/7033111 |
| LibreVNA, several in one "compound" | 529 each (page) | 1 antenna each | 100 kHz to 6 GHz | not published | the software sets phase between units to zero (manual), so it does not work as shipped | tindie.com/products/ryanyu/librevna ; github.com/jankae/LibreVNA manual |
| bladeRF 2.0 micro xA4 | 540 each (page) | 2 RX | 47 MHz to 6 GHz | not published on the page | each board has its own oscillator; one RX per board must hear the sent tone | nuand.com/product/bladerf-xa4 |
| USRP B210 board | 2,483 (page) | 2 RX | 70 MHz to 6 GHz | under 8 dB (spec sheet) | same as above, at 4.6 times the price | ettus.com/all-products/ub210-kit ; b200-b210_spec_sheet.pdf |
| FMCOMMS5 board plus ZC702 carrier | 1,873 (page) + 1,160 (summary, AMD list) | 4 RX on two chips | 70 MHz to 6 GHz | chip 2 to 3.8 dB (summary) | phase between the two chips must be measured again after each retune (maker wiki) | digikey.com/en/products/detail/analog-devices-inc/AD-FMCOMMS5-EBZ/5004764 |
| USRP N310 | 21,868 (page) | 4 RX in two pairs | 10 MHz to 6 GHz | not read | phase not repeatable after retune (maker page) | ettus.com/all-products/usrp-n310 |
| USRP X410 / X440 | 29,950 / 27,579 (summary) | 4 / 8 RX | to 7.2 / to 4 GHz | not read | X410 offers no phase-coherent mode, X440 stops at 4 GHz (summary) | ettus.com |
| PZSDR P047 (crowdfunded) | 6,699 pledge (page) | 8 RX | to 6 GHz | not published | delivery "by November 2026" has passed, shipping not checked; coherence not stated; needs amplifiers in front | cnx-software.com article of 2026-06-11 |
| Bare chip AD9361BBCZ | 453 each (page) | 2 RX | 70 MHz to 6 GHz | 2 to 3.8 dB (summary) | a board would have to be designed | digikey.com/en/products/detail/analog-devices-inc/AD9361BBCZ/4439647 |

## The switch

The figures "without them" already are one receiver shared between 8 antennas. A switch changes nothing. To buy back 6 dB with time it takes 4 times the listening at every spot (32 minutes instead of 8, at each of 32 spots) if the breathing stays in step all that time, and about 16 times with a detector that cannot rely on that (calculated). The "8 minutes" runs already mean over 2 hours with two radars (Owl, channel 20:50), so this is not usable. The switch's own speed does not matter next to that.

## Verdict after attacking the four-board line (20:55 onward): it falls as a purchase

Do not buy four. "Keeps 6 dB" is not supported by anything measured. One board (USD 540) can test what would kill it.

| | Best option | Price (USD) | What it gives | Status |
|---|---|---|---|---|
| Before | Four bladeRF xA4 for one radar | 2,160 + unpriced parts | 4 antenna channels, 6.0 dB | paper only |
| After | One bladeRF xA4 as a bench test | 540 + splitter and cable (not priced) | answers on step speed, phase and noise; no gain yet | buy only this, if hex wants the channel route |
| After, for more reach now | Second cheap radar on the opposite side: LibreVNA 529, 8 antennas LP0965 at 116, switch 183 | 1,640 (calculated) | see the next table | calculated from page prices and simulated echoes; needs access to two sides |

### Findings of the attack

| Question | Found | Status |
|---|---|---|
| Do four boards stay in phase on a shared clock? | No. A user with two boards and a shared clock got random phase between boards, and steady phase inside one board (standard deviation 0.3 to 3.4 degrees). No staff answer. My design divides by a copy on the same board, so it does not need phase between boards. It does need steady phase between the two inputs of one board after each retune, and no page I found shows that for this board. | measured by others (one forum user, April 2024); retune case not found |
| Maker's forum on start time | A shared clock and trigger still gave random sample delays on two xA4 boards (GitHub issue 908). Each board needs guard time round every step. | search summary |
| How long is one sweep? | A user measured 5.6 ms per immediate retune and 0.6 ms with queued retunes (queue of 16 by their reading). One tone per retune: 401 x 5.6 ms = 2.2 s per sweep, too slow for a chest at 0.2 to 0.5 breaths per second. Sending 7 tones at once inside the 56 MHz band needs 58 retunes: 0.32 s immediate, 0.035 s queued, plus listening time. So it can be done, with new software. | user report; sweep times calculated |
| Stored fast retunes | 256 per opened device, then the call fails; the fix is not merged (pull request 1078). 58 steps fit, 401 do not. | page |
| Data to the PC | Four boards, 2 inputs each, 61.44 million samples a second, 4 bytes each, is 2.0 GB a second. That needs several USB controllers, a lower rate with more steps, or new code in the board's chip. | calculated |
| Noise figure at 1.6 to 4.8 GHz, no amplifier | Not found for this board. The bare chip is 2 to 3.8 dB; the board adds loss in front. A public test group listed the measurement as a task and the page shows no result. The simulations assume 6 dB. Maker's amplifier BT-200: USD 30, about 0.5 to 5 GHz (retailer). | not found; chip figure is a search summary |
| Strong copy leaking into the antenna input | Chip isolation is about 50 to 70 dB (datasheet, search summary). A steady leak is removed with the steady walls. A leak that changes with each retune is not. | untested |

### The same money spent another way

Listening time costs nothing and does not work: 6 dB means 4 to 16 times longer at each spot, on top of over 2 hours.

Second radar against 6 dB on one side, mean chance of hearing a standing person over a 0.5 m floor grid (`sim/lab/heron_side.py`, calculated from the fitted echo model, so compare the columns only):

| Villa, sides | One side | Same side + 6 dB | Other side + 6 dB | Both sides, no extra channels |
|---|---|---|---|---|
| G501 front, back | 0.16 | 0.24 | 0.24 | 0.29 |
| G501 west, east | 0.13 | 0.18 | 0.22 | 0.27 |
| G502 front, back | 0.24 | 0.35 | 0.25 | 0.37 |
| G502 west, east | 0.18 | 0.27 | 0.17 | 0.28 |

- The second side wins or ties on the mean in all four, and it needs no guess about which side is the good one.
- It does not win everywhere. For sitting people it is equal or slightly behind. In the share of floor at 0.5 chance or better, one side with 6 dB is ahead in 4 of the 8 cases (G501 front and back, G502 front and west).
- The curve behind these numbers does not carry well between villas (see `deaf_map.md`).

### Test before any money beyond one board (limits set now)

1. 58 steps in under 0.25 s, so 4 sweeps a second.
2. Return 100 times to the same frequency: phase of antenna divided by copy shows no 180 degree jumps and scatters under 1 degree.
3. Noise figure 8 dB or better at 1.6, 3.2 and 4.8 GHz (with the amplifier if needed).

Any one fails: drop the boards. The next 8-channel unit seen is the P047 at USD 6,699, with its own unknowns.

### Thinking notes

- Weakest claims, worst first: the 6 dB is usable; the board can step fast enough; its noise is near 6 dB.
- The question that changes the purchase: does the phase between one board's two inputs survive a retune?
- Same kind of problem, already solved: network analyzers divide each receiver by a reference receiver.
- Class of mistake in my old line: I priced a part count and took a channel count for a working instrument. The LibreVNA "compound" row had the same trap.

Sources opened: nuand.com/product/bladerf-xa4 ; nuand.com/forums/viewtopic.php?p=18615 ; nuand.com/forums/viewtopic.php?p=19492 ; github.com/Nuand/bladeRF/pull/1078 ; nuand.com/libbladeRF-doc/v2.5.0/tuning.html (bladeRF1 timings only) ; gitlab.com/librespacefoundation/sdrmakerspace/sdreval work item 20.
