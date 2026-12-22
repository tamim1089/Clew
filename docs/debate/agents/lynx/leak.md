# The 112 dB, taken apart (lynx, 23:12)

Calculated by sim/lab/lynx_far_leak.py unless a link says measured. Nothing measured by us.

## What is in the 112 dB
112 dB is transmit leak (assumed 35 dB antenna isolation, -29 dBm) over the person (-141 dBm, pole 2.8 m). Under the leak sits the garden wall face, -52 dBm. So taking the leak down helps by 23 dB at most: 89 dB stays (66 dB from 6 m) unless something cancels the wall echo too.

## Before the receiver
| way | gain on the leak | receiver then needs (2.8 m / 6 m) | source and catch |
|---|---|---|---|
| nothing | 0 | 112 / 90 | 35 dB is my assumption |
| antennas 1 m apart | 5 dB | 107 / 85 | Friis, side gain taken as 0 dBi (unknown) |
| 1 m and a metal screen 0.3 m above the line | 26 dB (leak below the wall echo) | 89 / 66 | knife edge, calculated; ground and pole reflections not counted |
| two boxes 10 m apart, one sends, one listens | 25 dB | 89 / 66 | Friis; also removes the radio chip's own leak |
| cancel path from the second transmit port | 42 dB on everything that stands still | 70 / 48 alone; 47 / 24 with a screen | measured, 41.6 dB at 2.472 GHz, 20 MHz, stable 30 min, with a 13 dB circulator too: https://arxiv.org/abs/2412.08612 (FMComms2 board, same AD936x family, not a B210). That it also takes the wall echo is my reading |
| time gating | none in front of the converter | unchanged | the B210 cannot switch in about 100 ns; gating in software only removes noise that is common to all tones |

## What the receiver can do in 10 s (0.1 Hz)
- Thermal noise: 147 dB under -29 dBm (8 dB noise figure). Converter: about 150 dB (12 bit, 65 dB over 30 MHz assumed, with spreading gain). Neither is the limit.
- The limit is wobble at 0.3 Hz. For 10 dB margin it must be under -112 dBc/Hz (112 case), -88 (89 case), -66 (66 case).
- B210 wobble at 0.2 to 0.5 Hz: no published figure found. Unknown.
- Dividing by a second receive channel removes what the two share (measured for Wi-Fi cards: https://arxiv.org/abs/1907.03994 , breathing to 8 m, 5 m through a 10 cm wall). What stays is each channel's own flicker: amplifiers measure -105 to -141.5 dBc/Hz at 1 Hz (https://arxiv.org/abs/1001.2047 table 1), so about -100 to -136 at 0.3 Hz if it rises as 1/f.
- So 89 dB has 12 dB to spare on the worst amplifier in that table, 112 dB does not on most of them.

## Measured figures from others
| who | what | figure | how well I saw it |
|---|---|---|---|
| Kristensen and others | breathing-like target (plate, 1 cm), no line of sight, one SDR | 10 m, 6.5 dBm amplifier output, 42 dB cancel | paper read |
| FarSense | breathing, Wi-Fi card, ratio of two antennas | 8 m line of sight, 5 m through 10 cm wall | paper read |
| Zhang and others, LoRa, B210 receiver, DOI 10.1145/3397326 | breathing | 25 m, 15 m through a wall | search summary only, the pages refused; power unknown |
| B210 chip's own transmit-to-receive leak | Ettus list | "better than 60 dB would surprise", another guess 48 dB; nobody measured it there | opened: https://go.mail-archive.com/usrp-users@lists.ettus.com/msg16562.html |

Nobody I found hears a person through two walls at 27 m with a USRP.

## Cheapest change
1. One box: the two antennas 1 m apart with a metal sheet between. Costs a sheet and a longer cable (not priced). Risk: the chip's own leak, maybe 48 dB, is then the biggest signal (99 dB needed).
2. Two boxes, one sends and one listens, 10 m apart. The second B210 is already in the full set (USD 2,483, opened on https://www.ettus.com/all-products/ub210-kit/ today). No chip leak, and the direct path is the phase reference. This is my choice.
No different radio yet. Restate test 1: 89 dB under the biggest signal for the two-box layout (112 dB stays the line for one box as drawn now). Measure the chip's own leak first: cables only, free.

## Tone step: 3.7 MHz (Raven's number, taken at 23:13)
At 3.7 MHz the range repeats at 40.5 m: our own leak folds to 3.4 m behind the house's far wall (37.1 m), and the house stays clean of echoes from as far as 62 m. 866 tones over 3.2 GHz. My 2.5 MHz only moves that 62 m to 82 m. docs/hardware.md still says 2.5 MHz (Seal's file, to change).
Note: with two receive channels the B210 gives 30.72 MHz at once, so people range bins are about 4.9 m: the garden wall at 20 m and a person at 27 m are only 1.4 bins apart.

## Seal's point, not yet folded in
Seal calculated that sorting by range pushes the leak down 92 dB but the house front wall only 15 dB (38 with two tunings), so the front wall, not the leak, is the hard signal. That fits the table above: after the leak is moved away, the wall echo sets the number.
