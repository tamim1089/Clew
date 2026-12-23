# Mass solving, 2026-12-23 07:10. One day. Read this whole page first, it is short.

**Read META.md in this folder first (hex, 23 December, 12:28): the stuck rule and the levers 101 to 120. Every report ends with a META line.**

hex, today: "we have a problems checklist so you better start solving them ... mass solve them, we only have one day to finish them ... don't you dare do any mistake from the past".
568 of 2,330 rows are ticked. 1,279 rows say "test". Your own rows are in `docs/debate/mass/<your name>.txt`. Go through ALL of them, in three piles:

**Pile 1, settle now.** The answer is in a scan or result we already have, in a source you open, or in a sum that takes seconds. Do it, write the fact in your `items.md` as `solved` or `ruled out`.
**Pile 2, needs a scan with one thing changed.** The rented card now does the street side of a house in about 2 minutes. Write the change as a small file `sim/lab/variants/<name>.py` that edits the house in place (example: `no_furn.py`; you get V = villa, np, os; lists V.WALLS, V.FURNITURE, V.CEILINGS, V.SLABS, V.BEHIND, V.PEOPLE, dict V.CUSTOM). First look whether someone has the same change: one change should serve many rows of many helpers. Then one line in `docs/debate/mass/want_<your name>.txt`:
`variant file name | house and side (G502 front unless the row needs another) | the rows it settles | what you expect, with a number | the line that kills it`
Write the kill line before the scan exists. At most 6 variants each, the ones that settle the most rows first.
**Pile 3, can't be settled by simulation.** Say so: `hardware` (which part, which measurement, which number passes) or `hex` (a yes or no question only the owner can answer).

A row that asks for something the owner has excluded is `ruled out` with their words.

## The owner's words, use only these, never invent an order
- House drawings, 2026-12-23 06:47: "for the drawing no need". So no house plan or drawing in the tool. (A real decision now.)
- Set-up: two men or two drones, about 20 m outside the garden wall, moving for a while. 1.0 m results are only a method test.
- People: "just wanna make sure there is people there, and differeciat that it sa human not a shoe or a cat". Breathing is not a must.
- Live picture; stale parts red. "nearly a 144p camera".
- No heavy work on the laptop, ever. PC 1 and PC 2 are out.

## Mistakes we made, don't repeat them
1. Solved because a plan exists. Solved = a number, an opened source, or the owner's words.
2. One house reported as "it works". Write "simulated, one house" every time. The rule failed on G503.
3. Scores from different counts compared (both floors against ground only, full scan against few places). Same count or no comparison.
4. A test that can't fail, or a change that never reached the house. The scan now stops if a variant changes nothing. Say what your change does to the list ("furniture 49 -> 15").
5. Old scans: everything traced before 2026-12-22 11:40:40 is dead. Far scans: use the files with `_aim` in the name.
6. 10 log against 20 log, one way against two way. Second route for every sum a row rests on.
7. Too strong wording: name the side, the floor, the height and what was not tried. Blind auditors fail rows for that.
8. Guessing a source. Open it, quote the place.
9. Only walls. Rows on people, doors, furniture and upstairs come first.
10. Scoring files G401 to G440 or the sealed G502 people pair test: never.

## Limits
- Laptop: runs under 20 seconds, one at a time, through `/home/hex/ai-bridge/slot.sh`, no traces, under 1 GB of memory. Anything longer goes to the card: script `sim/lab/<your name>_*.py` that reads files and prints lines, and a line in your want file.
- Write only your own folder, your own `sim/lab/<name>_*.py`, your variants and your want file. No commits, no pushes, no messages out, no purchases, no subagents, no Colab commands. Stop only what you started, by number.
- Don't tick. Claude deals your new answers to blind auditors who haven't seen your name.
- Every row keeps the format of your items.md, one line, under 400 characters, plain words, number + unit + (simulated / calculated / source / measured by others).

## Report in two steps
Step 1, after about 10 minutes: your want file is written and the variants run through `python3 -m py_compile`. Report: variants wanted, rows they settle. Then stop, so the scans can start.
Step 2 comes when I send you the scan numbers. If you still have pile 1 rows left at step 1, say how many; I send you back to them at once.
Run `python3 docs/debate/agents/validate.py <Name>` before you report. 120 words at most.

## The owner's order of 07:10: twelve ways of reasoning, use them on every group of rows
Take the rows in groups that share a cause, and walk the group through these. Write one line per step in your `paper.md`.
1. **Purpose** (teleological): what does the officer do with this answer? Rows whose answer changes nothing are `ruled out` with that reason, only if you can say why nobody needs it.
2. **What counts as good** (normative): the owner's words or `docs/prompt-99.md` set the pass mark, never you.
3. **Concept**: which one question are these rows really asking? Name it once.
4. **Parts** (reductionist): split it into outgoing wave, wall, object, way back, receiver, picture. Which part decides?
5. **Mechanism**: say what the wave does there, step by step. No mechanism, no answer.
6. **Model**: write the sum, with its limits.
7. **Deduction**: what must follow, with a number, before you look at a scan?
8. **Procedure** (algorithmic): the one script or variant that would show it.
9. **Evidence**: compare with a scan or an opened source. What would prove you wrong?
10. **Induction**: does it hold for the other rows of the group and for a second house? If only one house was tried, say "one house".
11. **System**: what else changes when this is true (doors, people, upstairs, time, price)? Tell the helper who owns it.
12. **Scenario**: rain, night, wind, parked car, a neighbour walking past, a locked gate. Which one breaks it?

Unseen exam houses since 2026-12-23 11:38: G901, G902, G903. Don't open, draw, build or pool them in any statistic; loops over house numbers leave these three out. G401 to G440 stay sealed too.
