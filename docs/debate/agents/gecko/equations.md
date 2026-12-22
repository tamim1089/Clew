# Four equations for the write up, each checked (Gecko, 2026-12-22)

| what | equation | number | checked by |
|---|---|---|---|
| depth cell | dr = c / (2 B), B = 3.2 GHz | 4.7 cm (calculated) | hand: 3.0e8 / 6.4e9 = 0.0469 m |
| wall loss, there and back | L2 = 2 x (block loss one way + plaster) | 22 to 34 dB for a dry 20 cm hollow block (block measured by others, plaster calculated) | hand: 2 x (10.9 + 0.5) = 22.8, 2 x (14.9 + 2) = 33.8 |
| mirrored garden wall | path antenna, house, garden wall, house, antenna = 2a + 2g, a wall at depth D gives 2a + 2D, so the copy sits at D = g | g = 2.08 m on G502 east (before the code takes its delay off) | DECISIONS CHECK, range predicted 5.74 m and found 5.74 m (simulated) |
| extra depth behind a block | dD = t (sqrt(eps) - 1) | 17.4 cm for t = 0.20 m, eps 3.5 (calculated, solid). The simulator's hollow block gives 21.4 cm | hand: 0.20 x 0.871 = 0.174; otter_delay_out.txt |

Receiver noise is a fifth: noise per tone sigma^2 = kT NF / (t_tone P G). claude_p1_noise.py, rerun today: 99 % of 255 wall places over +10 dB from the better side (simulated, noise calculated).
