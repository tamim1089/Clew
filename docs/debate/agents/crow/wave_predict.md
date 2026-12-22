Written 23:21, before any wave field of the house exists.
G503 ground floor, 2.4 GHz, frozen straight-line fit (crow_ct.py, limit 1.0): front-to-back walls 0.20 shown (0.05 to 0.40), 0.50 wrong; side-to-side 0.15 shown, 0.50 wrong. So dead as frozen.
First Rytov, same data: better, 0.40 shown, 0.45 wrong. Still dead: a 20 cm and 10 cm block wall shifts the phase by several turns in total, more than first Rytov is good for.
Empty house with cabinets: 3 m or more of wall drawn that is not there.
Kill line: under 0.50 shown or over 0.30 wrong.

Queue (card): files crow_wave2d.py and wave_scene_G503.npz in /content/crow_wave
crow_wave_check | 10 | /content/crow_wave | BATCH=8 python crow_wave2d.py bench wave_scene_G503.npz bench
crow_wave | 150 | /content/crow_wave | SCENES=shell,full python crow_wave2d.py run wave_scene_G503.npz out
crow_wave_empty | 90 | /content/crow_wave | SCENES=cabinets python crow_wave2d.py run wave_scene_G503.npz out
Home: out/*.npz (under 3 MB). Laptop: python sim/lab/crow_wave2d.py score docs/debate/agents/crow/wave_scene_G503.npz <folder>

CHANGE written 23:48, before any house field was scored; the guess above stays as it was.
Cut run: units in front and behind only, every 4th sender (19 of 75), travel 30 m, same 1 cm cells. Lane line:
crow_wave_cut | 40 | /content/crow_wave | PAIRS=fb STEP=4 TRAVEL=30 BATCH=10 SCENES=shell,full python crow_wave2d.py run wave_scene_G503.npz cut
Straight rays on this cut: front-to-back walls 0.97 shown, 0.09 wrong; side-to-side walls 0.39 shown, so the cut decides front-to-back walls only.
Not decided: side-to-side walls, the empty-house control, 6 GHz, upstairs, other houses, unknown outer walls.
1.25 cm cells (4.2 per wavelength in block) rejected: slab error 0.69 dB, over the 0.5 dB gate (wave_cut.txt).
