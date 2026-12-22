# Ant: would the wall rule survive real walls? (calculated on our block model, checked against measured block losses)

## By hand, written before the run
Offset after focusing = true outer delay minus 15.3 cm. Dry plastered hollow block: about 25 - 15 = 10 cm, inside -5..35. Bare block: plaster is 2 x 1.5 cm at root 2.1, so 3 cm less: 7 cm. Damp (concrete eps x1.5, root 2.4 to 3.0 on 12 cm solid): 7 cm more: 17 cm. So delay should pass almost all hollow recipes; solid 20 cm concrete damp is the one near the edge (20 x 2.0 = 40, minus 15 = 25). Loss: solid concrete 40 to 53 dB one way against 15 for block is 50 to 75 dB more two ways: far past any margin.
Weakest claims (step back): 1. damp permittivity is assumed, no source. 2. the block recipes are our drawing, no UAE block measured. 3. one chain calculation stands in for a focused map.

## Result, 22:50 (`sim/lab/ant_recipes.py`, `ant_recipes_tally.py`, outputs `recipes_dry.txt`, `recipes_damp.txt`, `recipes_tally.txt`)
24 outer 20 cm block recipes. Offset = how deep the echo lands after the focusing took off 15.3 cm. Loss = two ways through the outer wall, mean power 1.6 to 4.8 GHz. Checked: solver order 3 against 6 on 4 recipes differs by under 0.8 cm and 0.5 dB.

| | offset cm, middle (range) | inside -5..35 | loss dB, middle | under 35 dB (middle house) | under 31 dB (weakest house) |
|---|---|---|---|---|---|
| dry, render | 14 (5 to 23) | 24/24 | 20 | 24/24 | 24/24 |
| dry, bare | 10 (-3 to 21) | 24/24 | 19 | 24/24 | 24/24 |
| damp, render | 8 (4 to 27) | 24/24 | 39 | 4/24 | 0/24 |
| damp, bare | 8 (3 to 20) | 24/24 | 36 | 9/24 | 4/24 |

The damp rows use an ASSUMED permittivity (x1.5) and loss (+0.05), which adds about 18 dB two ways. Wilson measured a cinder block wet at only 1 to 4 dB more two ways. On that measurement damp hollow block passes; the damp rows above are a harsh case, not an expectation. The damp offset coming out below dry is probably the loss killing the bounces inside the cavity (not tested).

Loss a house can bear = its own outer block plus how far its loud inner echoes (75th percentile over lanes) sit above -46 dB: G501 35, G502 44, G503 37, G504 31, G505 31 dB. "Passes" means the loud echo still clears the floor, not that 0.50 of the walls is drawn.

Measured walls, two ways: Stone dry block 22 to 30 dB and Zhekov cavity block mean 25 to 26 pass. Wilson cinder dry 13 to 21 and wet 15 to 25 pass. Zhekov's worst tones 48 to 56 lose those tones only. ITU dry solid concrete 36 is on the line. NIST solid concrete 80 to 106 fails.

## Which share of UAE walls
Not known. No UAE block has been measured and no survey of wall types was found. From files already here (not reopened by me): one Dubai bill has 250 mm thermal block outside (loss about 28 to 32 dB two ways, delay inside the window, so on the line) plus concrete columns (fail); one UAE villa study has 5 % solid among its 20 cm block; a thesis says outer walls are half block, half 200 mm concrete, and if so about half fail.

## Why walls fail
Loss, not delay. Delay stays inside the window in every recipe.

## Where our simulated walls are kinder than real ones
No mortar, grouted cells, columns, beams or rebar. No stone cladding or metal foil. Damp changes only loss in the house simulator, never delay. The same solver makes and reads the echoes, and the focusing gets the true outer thickness and permittivity from the house file. Dry hollow block loss itself is not kinder: our drawn block is 1.4 dB darker than Stone's per way (block_drawn.py).

## Correction, 22:53: columns are IN
G501 to G505 have 30 cm concrete column strips in the outer walls (4, 4, 3, 3 on the four sides) and beam bands at both floor tops (`villa_hard.py` sets `rc_s`, `rc_z`; `walk_hollow.py` builds them; checked by loading each villa). The free-standing `COLUMNS` list is empty on purpose. Metal ducts, two outdoor AC boxes on the facade, indoor AC, TVs, mirrors, heaters, doors and coated glass are in too. My "no columns" was wrong. What is missing: rebar as a grid, mortar joints, stone cladding, foil, metal shutters, damp delay.

## What the missing things would cost, ranked (through the outer wall, so walls, people, doors and furniture behind it lose the same dB; not computed separately per target)
| rank | missing thing | extra loss, two ways | extra depth | status |
|---|---|---|---|---|
| 1 | metal foil insulation | about 190 dB: blind | none | calculated, 9 um sheet; no source that UAE walls use it |
| 2 | damp | +6 (light) to +19 dB (heavy) | +2 to -6 cm | calculated on assumed values; Wilson measured wet cinder block only +1 to 4 dB |
| 3 | stone cladding 3 cm | +3 dry, +7 wet | +5 to 7 cm | calculated, assumed stone values, no air gap or anchors |
| 4 | rebar | about +6 dB, only where there are columns or beams, which already block most | 0 | from NIST grid figure in our sources file |
| 5 | mortar joints | under 1 dB | 0 | estimate |
| 6 | metal shutters | about 0 for walls; windows are already coated glass | 0 | estimate |
| - | AC units on the wall | already in (two, low on the facade) | | read from the code |

Not on the list but bigger than all but foil: a whole 200 mm concrete wall (+50 to 75 dB, NIST against block) and 250 mm thermal block (+2 to 6 dB, +3 to 9 cm, earlier repo calculation).

## Smallest scan that shows the worst realistic one (damp)
`sim/lab/ant_wet_scan.py` (check mode run; the trace itself not run here). G503 west and east, compare with the dry G503 scans we have. Queue lines:
`wet_g503_w | 60 | /content/clew | python3 -u sim/lab/ant_wet_scan.py G503 west 1.0 40 d100_wet_fb40 no_ext_bound`
`wet_g503_e | 60 | /content/clew | python3 -u sim/lab/ant_wet_scan.py G503 east 1.0 40 d100_wet_fb40 no_ext_bound`
Written before any run: with heavy damp the frozen wall rule on G503 falls from 0.50 shown to under 0.25, because the margin over the -46 dB floor is 19 dB and damp takes 19. If it stays at 0.40 or more, my loss estimate is wrong. Set NEON_RAYS to whatever the dry G503 scans used, or the two cannot be compared.

## Damp scan at 20 m (queue lines, after the far scans; not run)
wet_far_g503_w | 60 | /content/clew | FAR=1 ROWS=2.3,2.8 NEON_RAYS=8000000 python3 -u sim/lab/ant_wet_scan.py G503 west 20 far20_pole_wet
wet_far_g503_e | 60 | /content/clew | FAR=1 ROWS=2.3,2.8 NEON_RAYS=8000000 python3 -u sim/lab/ant_wet_scan.py G503 east 20 far20_pole_wet
Minutes (60) are a guess, not measured. Damp values are assumed (permittivity x1.5, loss tangent +0.05): harsher than materials.md uses (x1.3, +0.05).

## Damp score at 20 m, frozen 23:06, before any damp far file exists
`sim/lab/ant_damp_score.py` (sha in damp_score.sha); run `ant_damp_score.py G503` through slot.sh after the four G503 pole files (dry and wet, west and east) are in results/neon/. Verdict lines and the prediction (inner walls 8 to 20 dB weaker against the face) are in its first lines. Card order: after the street side scans.
