# Badger, 22 December: the union turns, thin faces, and the hardware list

Numbers are calculated unless marked.

## The union turns

Checked with the library's own hash redone in numpy (sim/lab/badger_hash_check.py): 66,000 chains x 36 receivers in 2^27 slots.

| turns | entries lost | chains lost for over half the receivers | two traces differ at |
|---|---|---|---|
| 1 | 1.8 % | 0.75 % | -18 dB |
| 2 | 0.03 % | none found | -32 dB |
| 4 | none found | none found | |

The keys work. 2 turns are enough for the table; turns 3 and 4 only help with ray luck. Whole chains go missing because the receiver number changes only the lowest 6 bits of the key. A mixing line removes that part and leaves the 1.8 %, so it does not replace the turns.

In the edits:
1. turn() shifts only the 90 % aimed rays. The 10 % even rays point the same way in every turn. Add the shift to them.
2. keep_first and rim_pairs.merge look 5 x UNION neighbours back. Add a check after keep_first: no two kept paths of one pair share kinds, surfaces and points to 1 cm.
3. rim_pairs adds no rim twice. I had not read seams.py: it looks only 2 neighbours back for a second sheet, and joined copies break that (Claude found it). drop_repeats, straight after the join, reads right.
4. turn() exists only with AIM set.
5. Every one-turn scan has this table fault, more the more chains it has.

The 14,000 paths that differ between seeds: the table explains under 1,000 of them, so most are rare paths found by some rays and not others. A count is not a power. Judge them by the dump's "only in one run" rows.

## After union_check2 failed (4 turns -6 dB at 6 to 7 m)

EVEN=1 (bounce and pass 50/50) starts from the wrong coin. sim/ray_share.py replaced the library's strength-weighted coin, and neon_hood_test.py sets RAY_PASS=0.8, so bounce is 0.2. About 100 rays per turn still meet a 1 m2 corner chain at 29 m (20,000 rays per m2 x 0.8^2 x 0.2^3), so that miss is not the coin. EVEN=1 would give the corner 6 times more rays and deep inner walls (1 bounce, 6 passes) 7 times fewer. Run drop_repeats alone first; if ray luck remains, alternate RAY_PASS 0.8 and 0.5 by turn.

## The 3 cm face

A face narrower than the first Fresnel zone echoes weaker than a mirror by

    w x sin(g) / sqrt(lambda x d1 x d2 / (d1 + d2))

w is the width, g the angle between the face and the path. At 31 m each way and 3.2 GHz the root is 1.21 m.

- 3 cm: -32 dB even face on.
- The top of mirror_4 (2.0 m high) seen from antennas at 2.3 and 2.8 m, g = 0.6 to 1.5 degrees: -64 to -72 dB.
- From y = 6.7 m neither side face of mirror_4 (y = 6.13 and 7.33) can be hit first. If the dump shows a side face, a bounce off another wall comes before it.

Weight every scan: yes, on whole flat surfaces (join pieces in one plane first, or walls built of pieces get cut down), with the Fresnel factor from both edges in both directions, and no edge paths on faces under 9 cm. From 20 m this touches anything under about 1.2 m wide, so most furniture.

## Hardware (docs/hardware.md, version of 23:38)

**Step A: no change.** Two bladeRF xA4 with the pads, dividers and cables, about USD 1,645. Order this and nothing else.

**Test 1a is wrong as written.** The sitting person arrives at -143 to -147 dBm (lynx/split.md). The recipe plants the line 90 dB under -82 dBm, that is -172 dBm:
- 25 to 29 dB weaker than the person;
- 8.8 dB over the noise of a radio with the 8 dB noise figure the list asks for (30 s), so it misses the 10 dB pass line and reads "fail in a row of houses";
- the 112 step is -194 dBm, 13 dB under the noise, so the table would call the set-up wrong.

Run it like this: planted line at -145 dBm, main signal at -73 dBm (the 72 step) and at -55 dBm (the 90 step), reference port at about -40 dBm, no 112 step. The line then stands 36 dB over the noise, so a miss means the radio or the method.

**1b, one more control:** unscrew port 2's cable at the divider while port 2 still sends. The line must vanish. Switching port 2 off does not show leakage through the air.

**Test 0:** line up the two radios' hops from the received signal only, although one laptop drives both, because in the field there is no shared laptop. The 3 degree line can hardly fail (both receive ports share one oscillator); the timing can. libbladeRF.h has stored hop settings for this board; no time is published.

**A free test that can end the people plan first:** tests 2 and 3 with what hex owns. Phone hotspot 1 m on one side of the wall, laptop 1 m on the other, then the same spacing in open air, 10 spots, away from doors and windows. House wall 19 dB or more, or garden wall 20 dB or more: no people at 2.4 GHz.

**Step B is not a shopping list yet.** When it is:
- add a second computer: test 6 uses two boxes 5 to 20 m apart, one laptop cannot drive both;
- the L-com panel is a 2.4 GHz antenna and cannot carry the 320 MHz sway ruler: a third AN220207 instead (USD 49 plus 29 shipping, the panel is 98);
- no pass test needs the LibreVNA (EUR 1,050): buy it only if tests 2 and 3 are unclear.

**Street unit and side unit as the people pair:** yes on paper, the test decides. No purchase hangs on it.

Not checked: the card log of the path dump (I have only its summary from Claude), any real radio, any real wall.
