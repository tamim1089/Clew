# Missing furniture and fittings, one trace per side (Mole, written 2026-12-22 before any card run)

**Kill line.** A piece is "not seen" (its rows close) if, at every row on both sides, its own echo at its place is below the 90th percentile of the rest of the scene at the same depth, or under 10 dB above receiver noise. "Seen" closes nothing, because the tracer makes small things 17 to 25 dB too loud (row 5.10.2). "own echo" = paths that touched the piece; "rest" = the same trace without them.

**Predictions** (side that is nearer):
- Seen: metal chair, bunk, TV, bath, both columns, electric board, lift, pipes.
- Not seen: armchair, cushions, cot, desk, sink, shower, lamp, plant.

Fox's height sign needs rows 1.5 and 2.3 m: a column or pipe should hold its level at 2.3 m, a chair, bath or TV should drop by 6 dB or more.

Sizes and their sources are in the `PIECES` table of `sim/lab/mole_things_card.py`; many are marked assumed. Sources for the rest: IKEA product pages (Lycksele chair bed, Mydal bunk, Smastad desk), a bathroom fixture sheet and a shower-size guide found by web search (rough), a lift planning table for the car size.

Upload: `sim/lab/mole_things_card.py` and `sim/lab/things_score.py` into `/content/clew/sim/lab/`.

**Laptop try (made-up one-bounce paths, no tracing, `things_fake_east.txt`).** No new piece overlaps a wall or old furniture. The labelling, row split, focusing and file writing ran through, and each of the 17 pieces focused within 0.2 m of its own box. Its seen list says nothing about the real run, since there are no walls in it.

**Command, same card settings as tonight's low rows:**
```
things_e | 35 | /content/clew | python3 -u sim/lab/mole_things_card.py G502 east
things_w | 35 | /content/clew | python3 -u sim/lab/mole_things_card.py G502 west
```
Try first if wanted (about 3 minutes, not timed): add `--tiny` to the east line; it must print a non-empty seen or not-seen split and write both files.
Time per side: about 20 to 25 min (estimate from 839 s for tonight's four-row east scan). Host memory about 1.5 GB (calculated); card memory not measured, same settings as the low rows. Output about 2 MB per side.
