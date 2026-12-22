# Range wrap: which 20 m numbers used focus_column without it

The 8 MHz tones repeat every 37.5 m of path (18.74 m of range). From 20 m the path is longer, so the index has to be taken modulo the profile length. Checked by reading the code; one rerun on G502 west pole_fine.

## One line per script
| script | verdict |
|---|---|
| things_score.py (focus_column itself) | does not wrap; its own scoring reads only the low rows at 1 m |
| fox_far.py | faulty: no wrap, run on 20 m files (368 marks and 8 right on the 8 MHz pole file, already voided by Fox) |
| fox_drone.py | faulty: no wrap, run on 8 and 10 m files; Fox has voided it |
| fox_far_w.py, fox_drone_w.py, fox_shadow_w.py, fox_drone_side_w.py | wrap |
| fox_shadow.py, fox_drone_side.py | do not wrap; replaced by the _w copies, which the quoted shadow numbers come from |
| heron_far_json.py | faulty: its furniture step still runs the unwrapped fox_far.py; point it at fox_far_w.py before the next build |
| heron_live_build.py, heron_truth_page.py | focus nothing; they copy what the view file holds |
| crane_far_score.py, crane_far_c.py, crane_far_rows.py | wrap |
| crane_far_up.py | imports crane_far_score, which wraps |
| raven_floor_rule.py | wraps (loads through crane_far_c and crane_far_score) |
| upstairs_far.py | wraps |
| mole_far.py (the far door rule) | wraps (k % N) |
| mole_open_shut.py, mole_stair_find.py | do not wrap; no 20 m row quotes them |
| mole_things_card.py, things_join*.py, fox_box.py, fox_name.py, fox_furn*.py | do not wrap; their scans are the 1 m ones (by file names in the code; not rerun) |

## The number still on a page
app/live.html and docs/debate/agents/heron/far/view_G502_far20.json say the furniture rule "fired 178 times". That count came from the unwrapped code on the 4 MHz file. Wrapped, the same file gives 187 marks. The 4 MHz repeat is 75 m of path, so only the longest paths were hit there, yet the strongest spot went from 44 dB to 7 dB against the outer wall. The conclusion on the page (nothing drawn, more than 40 marks) does not change.

app/live_vs_truth.html draws no furniture from 20 m, so it carries no number from this fault. Wall lines on both pages come from crane_far_c.py, which wraps.
