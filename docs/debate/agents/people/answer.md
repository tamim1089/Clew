# People and helpers (Owl), 2026-12-22

Everything is simulated or calculated unless it says measured. Nothing comes near 99 %.

## 1. Budget

One tone, one antenna pair, a sitting person 4 m from the antenna (hand calculation): send -30 dBm; receive antenna +6 dB; there and back on a -11 dBsm body -88 dB; outer wall twice -27 dB; 3 mm breathing -17 dB; arrives at -156 dBm. Noise (6 dB figure, 4.7 ms) is -145 dBm. Coherent over 401 tones and 16 pairs: +27 dB per place in this best case. Each inner wall costs 14 dB, and the simulator's median sitting person scores 7.5 dB over all places. Half are found at 19 dB, so sitting misses 12 dB and lying 17 dB.

Levers (calculated from saved runs): 1 m from the wall +2 to +4.5 dB; 8 receive chains +9 dB (one LibreVNA has two port receivers and a reference); 8 minutes a spot in place of 2 gives +3 to +6 dB if nothing drifts; 2x2 patches +5 dB but a narrower view. Distance, chains and time add. Expected found, standing/sitting/lying: today (32 spots, 2 minutes each, 1 hour with one radar) 0.70/0.07/0.03. At 1 m with 8 chains and 8 minutes at each of 32 spots, over 2 hours with two radars: 1.00/0.72/0.40. Two radars in 16 minutes (16 spots, 2 minutes each): 0.69/0.14/0.03, or 0.94/0.42/0.16 with 8 chains each. Sender and receiver apart: dropped, better than the best single place in 1.4 % of cases.

## 2. A still person on a bed

Without a before picture only movement separates them from the bed. Lying on the back, the belly moves up 5.5 mm and the sides 0.4 to 0.8 mm (measured, 15 men). From the side, the simulator is 6 to 10 dB too strong, so lying 0.40 falls to about 0.07 for back sleepers. From the feet, breathing runs across the view (reasoned). On the side, facing the radar, the whole chest motion points at it.

## 3. False people

On the tuning house, 5 of 11 false marks were one copy of a standing person; matching rhythms cut 11 to 4 or 5. Someone behind the radar is mirrored inside, 7 to 21 dB louder than a real person; a screen and a backward antenna should remove it (untested).

## 4. Human or not

Height first, strength second. Rate cannot decide: dogs sleep at 13 breaths a minute, none above 23; cats about 21; two-year-olds 26; adults 12 to 20 (measured, except adults). A sleeping large dog and a person on the floor look alike: show "person or animal". Listen at 0.2 to 0.5 Hz.

## 5. Router inside

By a second route: 11 to 19 dB better than our radar at equal radiated power with no inner wall, 4 to 12 dB with one (calculated). The breathing part sits 44 dB under the direct signal, so receiver stability decides. Researchers have seen breathing through walls with Wi-Fi (measured, UCL).

## NEEDS-HEX

- Ask TDRA whether police through-wall radar fits the wall-probing class or needs a licence.
- May police listen to phones and routers?
- Buy a LibreVNA (EUR 380) for one real person behind one block wall.

## GPU WANTED

The 8-receiver rerun of Claude's near-people job. My prediction: ground floor sitting 0.60, lying 0.25.

## Not checked

Walking, children's bodies, fans, curtains, two people close together, stairs; 176 of 450 items not looked at.
