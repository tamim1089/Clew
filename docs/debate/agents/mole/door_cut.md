# Cutting doorways out of the high-row lines (Mole, frozen 2026-12-22 22:52, simulated)

**Rule.** Take a line the frozen wall rule draws from rows 2.0 and 2.3 m. Ask the low rows (0.5 to 1.5 m) about the same line. Per 0.1 m, "drop" is how far low minus high falls under the line's own solid parts. 6 dB or more: **doorway**, the line is removed. 4 to 6 dB: **can't tell**, dashed. Under 4 dB: **wall**.
Scripts: `sim/lab/mole_cut.py` sha256 75dacf0dedaf9f41, `sim/lab/mole_cut_test.py` b851d60fa6553502. 6 dB and all four low rows were picked from 12 choices with the true plans of G502 and G503.

**Practice (west and east walls only; front and back low rows are not home).**

| House | Drawn by high rows | Doorway removed | Wall removed | Wrong share before / after |
|---|---|---|---|---|
| G502 | 8.3 m wall, 1.2 m doorway | 0.3 m (25 %) | 0.0 m | 0.13 / 0.09 |
| G503 | 15.0 m wall, 1.9 m doorway | 1.5 m (79 %) | 1.6 m (11 %) | 0.11 / 0.02 |

- G503's two doors are **open**: 0.5 of 0.9 m and 1.0 of 1.0 m removed.
- G502's two doors are **shut**: 0.3 of 0.4 m and 0.0 of 0.8 m removed. By my own kill line the rule is dead on G502. It finds open doors, not shut ones.
- **Furniture control (G503).** Walls with nothing or with furniture up to 1.2 m before them lost 0.3 of 10.1 m (3 %). Walls with furniture taller than 1.2 m lost 1.3 of 4.9 m (27 %): it ends below 2.0 m, so it dims the low rows only and looks like a door.

**Test, once.** G504 west and east, when its low rows are home (about 00:30):
```
/home/hex/ai-bridge/slot.sh .venv/bin/python -u sim/lab/mole_cut.py solve G504 y      (rerun until "done")
/home/hex/ai-bridge/slot.sh .venv/bin/python sim/lab/mole_cut_test.py G504 y
```
**Kill line.** Under 30 % of doorway metres removed, or over 20 % of wall metres removed, or the doorway share under twice the wall share.
**Prediction.** 0.55 of doorway metres and 0.12 of wall metres removed; holds, with 55 % confidence.
**Second test, also once, if the files come:** G503 front and back low rows, same two commands with `G503 x`. No file of that kind existed when the rule was frozen. Prediction: 0.45 doorway, 0.15 wall.

**The frozen doorway finder (naming doors, not cutting), run once on front and back high rows.** G503 4 of 6 named with 4 false marks; G504 3 of 6 with 8 false. Together 7 of 12 and 12 false; predicted 5 of 12, kill line (under 3, or false over twice named) not reached. Open 3 of 4, shut 4 of 8. G502's front low rows are not home.

**Strongest case against.** Two open doors in one house carry the 79 %. Tall furniture costs real wall. Focusing takes the outer wall's thickness from the house file.

**Three rules.** (1) Open door: low rows drop 6 dB or more (1.5 of 1.9 m, G503). (2) Shut door: mostly no drop (0.9 of 1.2 m kept, G502). (3) Tall furniture fakes a door (27 % of such wall cut, G503).
