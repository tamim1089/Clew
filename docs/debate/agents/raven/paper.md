
## Mass solving, twelve steps (07:16:40)
### Group: what spoils the reading (P3.3.12, P3.3.13, P3.4.18, P2.10.10, P2.8.4, P2.10.19, P2.10.16)
1 Purpose: tells the officer how still to stand and whether to walk twice.
2 Good: walls shown and false metres on the same count, limit -32 untouched.
3 Concept: which error in the reading changes the drawn lines?
4 Parts: receiver (noise), position (phase), tone spacing (folding), processing (removal).
5 Mechanism: position error turns each echo's phase 4 pi e / wavelength; noise adds to each tone; spacing df repeats the range every c/2df.
6 Model: residual after removing a mean = 2 sin(phase/2); range repeat 18.74 m at 8 MHz.
7 Deduction: 3 mm = 23 degrees (small), 30 mm = 230 degrees (removal fails); noise 54 dB down cannot matter.
8 Procedure: sim/lab/raven_p1.py and raven_now.py.
9 Evidence: p1_out.txt. Wrong if false metres did not rise with error; they rise on both sides.
10 Induction: one house (G503 only in P2.10.16).
11 System: judge position error by false metres; the live view owner should show both numbers.
12 Scenario: wind on the pole is the 30 mm case; a neighbour's transmitter (jamming) was not tried.
### Group: what a viewpoint can see (P3.1.5, 3.1.6, 3.1.15, 3.2.7, 3.2.9, 3.2.14, 3.2.17)
1 Purpose: where the two men walk and how high they hold.
2 Good: a geometry number for 20 m.
3 Concept: from which places does a flat surface or a floor give a separate echo?
4 Parts: wall (mirror), way back, aperture.
5 Mechanism: a flat face returns only along its normal; height separates only by path difference across the rows.
6 Model: cell = wavelength x range / (2 x aperture); Fresnel radius sqrt(wavelength x range / 2).
7 Deduction: corner step 3 m = 8 degrees; 0.3 m of height = 3.5 m cell at 22.5 m.
8 Procedure: the sums, by resolution and by angle (both give 0.3 m for one floor).
9 Evidence: calculated, not scanned; edges and rough parts would break it.
10 Induction: any house at about this range.
11 System: upstairs needs rows 0.15 m apart, so a drone or a long mast (buying owner).
12 Scenario: wind moves height by cm, which is fine at pole angles.

## Rows with no scan asked: what would settle each group (07:19:11)
- P2.7.1, P2.10.7, P2.7.14: one trace with the antennas turned round (card script, not a house change).
- P2.7.2, P2.9.7, P2.10.12: a trace with a plate or curtain at the antennas, or the plate test on real antennas.
- P2.7.6, P2.10.14: make a second house file with 3 cm and permittivity errors and use it as the model of the outside.
- P2.7.7, P2.7.8, P2.7.12, P2.7.13, P2.7.15, P2.7.16, P2.7.17, P2.8.20, P2.9.9: code each filter on the stored aimed scans; kill if it shows under 7.0 of 23.7 m at no fewer false metres.
- P2.7.10, P2.9.2, P2.9.20: score all kept removals together on the yard_gone and base scans.
- P2.8.11: label training pieces by wall identity, then count.
- P2.8.14, P2.10.5: a far scan keeping the neighbour buildings, against base.
- P2.8.16, P2.8.18: a curtain run in a bigger box; join the queued east and west far scans.
- P2.9.4, P3.1.3: people scans at 20 m (Wolf's card job).
- P2.9.5: trace each source alone at 20 m and rank by level.
- P2.9.11, P3.3.1, P3.3.15, P3.3.16, P3.3.17: run the shake code on the stored scans with drift and sweep motion.
- P2.9.17: street-side only; a real neighbour 3 m off is a site fact (owner's plot choice).
- P2.10.11: a crossed-antenna trace for furniture and edges.
- P2.10.18: the queued house without inner walls.
- P3.1.9, P3.1.13, P3.1.14, P3.1.15, P3.1.16, P3.1.18, P3.1.19: need places the stored front walk does not have (corners, deeper walk) or a changed wall panel; one corner trace settles 3.1.9.
- P3.2.3, P3.2.11, P3.2.13: rows at 2.0 m and a through-slab drone row.

## Roof sum for P3.2.7 (07:25:52)
An upright face has a horizontal normal. A ray going down and toward it keeps its downward part after reflecting and only its horizontal part flips, so it goes on downward and cannot return to a sender above the wall top. A return needs a ray perpendicular to the face, which is horizontal, and no point above the wall top has one. Edges and the floor-wall corner (two bounces, which does return) are not covered by this; so the claim is for single mirror echoes only.

## Round 3 sums (07:33:32)
- Copy path: face at distance R mirrors the garden wall g in front of it: 2(R-g) direct, 2R+2g copy, so the copy sits at depth g for every R (P2.8.7, P2.8.9, P2.10.9).
- Ranking (P2.9.5): levels against the face from the earlier 20 m sum; removal to reach a person = level minus (-24 dB).
- Face echo noise (P3.3.15): -63 dBm face, -120 dBm noise a tone gives 57 dB; taken as 54 dB; distance noise = wavelength/(4 pi) x 1/sqrt(2 x 10^5.4) = 0.01 mm.
- Corner and turned antenna (P3.1.9, P2.7.1, P2.7.12, P2.7.14): mirror law and arrival direction.
- Left as test: P2.7.7, P2.7.8, P2.7.13 (filters not coded), P2.7.15 (one predicted-copy form took off under 1 dB, batch_out.txt; not a full test), P2.7.17 (needs sources on a surface), P2.8.11 (training labels).
