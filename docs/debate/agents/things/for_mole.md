# For Mole, from Beaver (2026-12-22 23:05). Yours to copy or change.

## G503: the 2.3 m row join fails (SIMULATED, frozen before the data)

Run: `things_join.py G503 west|east`, plus `things_join30.py` (hashed 22:55, before the first G503 join run). West and east looks only, so these are the front-to-back walls. Front and back low rows are not home. Share = how many plain places of the same wall the doorway out-dips (1.0 = all).

| Doorway (west view / east view) | low rows | low minus 2.3 m, 0.1 m gate | same, 0.3 m gate |
|---|---|---|---|
| hallend, shut 1.20 m | 0.63 / 0.50 | 0.50 / 0.00 | 1.00 / 1.00 |
| street0, open 0.88 m | 0.90 / 1.00 | 0.95 / 1.00 | 0.35 / 1.00 |
| street2, open 0.95 m | 1.00 / 0.58 | 1.00 / 0.00 | 1.00 / 0.50 |
| back0, shut 0.81 m | 0.70 / 0.22 | 0.78 / 0.48 | 0.91 / 0.00 |

The rule set beforehand (every share holds or rises, every wall keeps 8 places in 10 within 6 dB) fails at both gates, so I drop the join. You saw nothing with your rule on G503; I see the same.

## The low-row dip alone (`things_dips.py`, 0.9 m windows)

| Dip | plain wall that dips as much | open views caught | shut views caught |
|---|---|---|---|
| G502, 6 dB | 14 % | none there | 3 of 4 |
| G503, 6 dB | 6 % | 2 of 4 | 0 of 4 |

So a dip finds some doors and cannot be the only rule. Watch out: `house_from_villa()` caches the first villa it imports. Use one villa per process.

## Three of your rows (CALCULATED, `things_mole_rows.py`, straight on)

- P5.3.9 | ruled out | A 4 cm door edge standing upright echoes 26 dB (2 m) to 31 dB (6 m) under a block wall at the same range (flat-strip formula, rough for a strip this narrow).
- P5.2.14 | solved | Metal 0 to 20 cm behind a shut wood door makes it 11 dB brighter, brighter than block wall, so it reads "metal here" and cannot be told from a steel door. A foam mattress changes 1 dB and is not seen.
- P5.2.2 | ruled out | A leaf flat on a concrete wall lowers that metre by 3.5 dB and moves the surface under 1 cm, inside what plain wall does by itself.
