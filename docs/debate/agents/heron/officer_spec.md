# Officer view: drawing spec (2026-12-22, a proposal, not tried on any officer)

Program: `sim/figs/fig_officer_view.py data.json out_prefix`. Test input: `officer_test.json` (made up). Test pictures: `officer_test_page1_*.png` (officer) and `officer_test_page2_*.png` (the rest and our check), each at 390 and 1440.

## Reading order, officer's page
1. One sentence: what was heard (or that people were not listened for), and "A wall line can hide a door." when walls are drawn.
2. The plan. Floor name, scan time and source sit under it. An unsearched floor is one crossed strip.

The second page holds the rest: every "not searched", the list of what was not looked for, the source note and the key. Then, if the file has the truth, our score and radar beside the true house.

## Marks (all readable in black and white)
| Thing | Drawn as |
|---|---|
| Person heard | large solid disc with head and shoulders, word PERSON; thin ring = how far off it may be |
| Maybe a person | broken ring with "?", word "maybe" |
| Wall, sure | thick solid line. Only if the file gives a measured rate (`wall_rate`); else every wall is drawn as maybe |
| Wall, maybe | thick dashed line |
| Door, sure | gap with two posts, word "door". Open or shut only if the file says so |
| Maybe a door | the dashed wall runs on with a "?" in it, not drawn as an opening. Key: treat as wall |
| Furniture | plain rectangle, word "thing", dashed if unsure. No names, no beds or sofas drawn |
| Can't tell | grey with diagonal lines, darker than the page, with the words on the plan. Every searched spot starts like this |
| Not searched | crossed lines and the words NOT SEARCHED |
| Where the radar listened | black triangles outside the house |
| Officer | open square marked YOU; that side is at the bottom of every plan |

- How sure: two steps only, sure or maybe. No percentages: none has been checked on an officer or a real house.
- A shaded room does not mean "empty". The radar view has no green, no tick and no plain white room.
- Red is used only for people, and shape and words say the same, so a grey printout loses nothing.
- Person signs leave the key when people were not listened for, so a plan without red is not read as an empty house.
- At least 1.3 m is shown round the house on all four sides, so listening places stay inside the picture. A word with no room inside the house is dropped.

## Sources for the rules (opened today)
| Rule | Source | How much I read |
|---|---|---|
| Say what is missing; let the sure things stand out; show how old the information is | Endsley, "Designing for SA" workshop slides, uncertainty principles 1, 3, 4: situationawarenesssite.wordpress.com/wp-content/uploads/2016/07/04-designing-for-sa.pdf | the principle list |
| Solid for present, dashed for planned or not yet confirmed | NATO APP-6 symbols: en.wikipedia.org/wiki/NATO_Joint_Military_Symbology (present solid, planned dashed). Using it for "maybe" is my stretch of the rule | that section, secondary source |
| Fuzziness, place and lightness read best for "uncertain"; colour saturation and hue read badly | MacEachren et al. 2012, IEEE TVCG 18(12): geography.wisc.edu/cartography/projects/publications/MacEachrenEtAl_2012_TVCG.pdf . It tested point symbols, not lines; dashes on walls are not tested by it | the results pages |
| One screen; what matters most stands out; no decoration; don't rely on colour | Few, "Common Pitfalls in Dashboard Design": perceptualedge.com/articles/Whitepapers/Common_Pitfalls.pdf | pitfalls 1, 10, 11, 12 |
| Same plan drawn again for truth, same scale and place (small multiples) | Tufte's claim as quoted by Pew Research (2018): pewresearch.org/decoded/2018/12/20/how-pew-research-center-uses-small-multiple-charts/ | search summary only |
| Side A is the officer's front side | fire ground side names: handbook.mteriefire.com/w/Building_side_labeling . It names the sides; putting A at the bottom is my choice | the page |
| Colour not the only cue; marks at 3 to 1 contrast | W3C WCAG 2.1, 1.4.1 and 1.4.11: w3.org/WAI/WCAG21/Understanding/ | search summary |

Not found: the NFPA 170 wall and door symbols. The city pages opened show hazard symbols only, so the door and wall marks here follow common floor plan habit and are not a fire standard.

## Limits
- "PERSON" means the scorer said heard. The drawing does not check that. A false mark looks exactly as sure.
- The house outline is given to the radar, not found by it.
- Test to run: show the grey laptop picture for 10 s and ask "can someone be upstairs? can someone be at the back?" Both must get a yes.
