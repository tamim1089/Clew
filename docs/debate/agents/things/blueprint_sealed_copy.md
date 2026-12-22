# Beaver blueprint, 2026-12-22, written before reading Badger's or Owl's

**Principle:** find each thing by comparing two looks that share everything except that thing.

S = simulated, C = calculated, G = guess. Nothing was measured by us.

| Target | Measurement that holds it, from where | Idea from | Expected | Dies if |
|---|---|---|---|---|
| Ground floor walls | 1.0 m from the house, four sides, a screen behind the antennas down to the ground, three or more heights so the ground path from the yard shifts | Claude (screen, heights); Gemini and Claude (standing close) | 0.60 of wall metres at 20 % wrong if the yard falls 20 dB (Claude, G); 0.76 east and west with a perfect screen (S); 0 today | screen plus heights give under 15 dB |
| Upstairs walls | Same, a head at 4.0 and 4.3 m on a pole, because our radio class bars radar on aircraft | Gemini (Q4), Hawk, Owl | 0.60 (0.45 to 0.75) at 20 % wrong, yard removed, east and west (Hawk, C) | under 0.35 |
| Doors open or shut | Rows at 0.5 to 1.5 m compared with a row at 2.3 m along each wall | Gemini (low rows), Crane (the high row hears the wall above the door), comparison mine | open beats 85 %, shut 70 % of solid places; 50 % is a coin toss (G). One low row alone: open 8 to 21 dB weaker than wall, shut 2.5 to 8 dB (C, 1.6 to 3.7 m deep) | on G502 east the comparison raises the doorway no more than low rows alone |
| Stairs | Front or back: step corners echo 0.37 m apart, the nearest moving 1.1 m deeper per metre of antenna height | list item P5.6.6, sums mine from step size | visible from one side (G) | with real risers in the villa file no comb appears |
| Furniture | Low rows, minus what is the same all along the wall, minus what the 2.3 m row hears | mine | 5 of 18 pieces (3 to 7), 7 of 10 marks wrong (G, written before any scan) | under 3 of 18 |
| People standing, sitting, lying | Second radio, 2.4 GHz, 25 mW, on a tripod 2 to 8 minutes, two opposite sides; height of the mark for the pose | Claude; rules read by Owl and Seal; lying from above, Gemini | 0.92 to 0.95, 0.70 to 0.85, 0.50 to 0.72 found; 0.8 to 1.0 false people a house (Claude, G) | sitting under 0.60 at +30 dB |
| Against cat and shoe | A shoe on its own does not move, so it gives no movement mark. For a cat, height and movement size only add weight | Claude, Gemini | no number yet | a cat on a bed |
| Officer's picture | Walls sure, likely or unknown; a door only where the high row shows wall over a gap; furniture only where heard; the rest hatched "not searched" | Heron, Gemini, mine | none | officers read "not searched" as "empty" |

## The new join

Finding doors and furniture by subtracting a scan of the same house without them works only in the simulator. **The row above the door head is the part of that reference an officer can record.** At 2.3 m it hears each wall at the same place and moment, with the same block pattern and position error, and it looks over the doorway and most furniture. It gives the low rows the wall's own echo; they give it the door and the furniture. The two are compared as strengths, so no millimetre positions are needed. Ground wall scans with a 2.3 m row are already on disk.

## Kit and time

Two officers each walk one side, 1.0 m out, with a pole carrying heads at 0.5, 0.8, 1.2, 1.5 and 2.3 m, about 30 s a side. Then the people radios stand on tripods on opposite sides for 2 to 8 minutes and swap: about 20 minutes a floor (G). Screen foam weighs 4 kg per square metre (maker's sheet, read by Claude), so a 1.2 by 2 m screen is about 10 kg, too heavy to walk with. A LibreVNA for bench tests is 380 euro before tax (shop page saved in the project). Walking and people radios are not priced or approved; Seal calculates the wide 1 microwatt sweep does not fit the general rules.

## Three cheapest tests that could kill it

1. **Walls:** Claude's screen at three heights, running now. My guess: the yard falls 15 dB (10 to 22), 4 in 10 to reach the 18 dB needed. Under 15 dB the walls die, and doors and furniture lose their wall lines.
2. **The join, no GPU:** G502 east, today's low rows against the 2.3 m row on disk. My guess: the 1.41 m doorway at 1.63 m depth gains 3 dB or more of contrast, and on plain wall low minus high stays within 6 dB at 8 places in 10. Otherwise the join is dead.
3. **People:** Claude's run with 30 dB more; Claude guesses sitting 0.85. I have no number of my own.

## Not answered

P1.5 to P1.10. P2.1, P2.3, P2.5, P2.7 to P2.10. P3.4 to P3.6, P3.8, P3.10. P4.1 to P4.3, P4.6, P4.8 to P4.11. P5.6 (the simulator's stairs are floating treads), P5.8, P5.10, P5.11. P6.2 to P6.4, P6.6, P6.9 to P6.12. P7 except door widths (P7.1.15) and the rule that habit draws nothing (P7.9); known plans stay a separate track. All of P8, P9 and P10. P11.1 to P11.3 and P11.7 to P11.11. Sections not listed are touched in part.
