# Round 3: empty your test list (2026-12-23, morning)

862 rows are still "test". 353 have a scan or kill line written for them, 509 have nothing. Every row on your list ends today in one of these:

1. **Settled from what we have.** One script of yours, `sim/lab/<name>_batch.py`, goes over the stored files and prints one line per row: the number, the kill line, passed or killed. Group the rows: one pass over the data should answer ten rows or more. Laptop: one core through `/home/hex/ai-bridge/slot.sh`, under 60 s in all, no ray trace.
2. **Settled by a sum or by geometry.** If a worst-case sum already decides it (far under noise, far over, off by a factor of 5 or more), do the sum in the same script and settle it. Label it calculated.
3. **Settled by a scan that is in the queue.** `docs/debate/mass/queue_now.txt` lists them. Write the row, the scan and the kill line in `docs/debate/mass/want_<name>.txt`.
4. **Settled by a new card job.** Only when it answers five rows or more. Write it as one script that runs on the card (`python3 -u sim/lab/<name>_card.py`), resumes from what is done, needs under 6 GB of card memory and under 10 minutes, and prints one line per row. Test it here with a dry run that traces nothing. Name it in your report; I put it in the queue.
5. **Hardware.** The row can only be answered with a real antenna, wall or person. Say what to measure, with what, and the number that decides.
6. **Dropped.** The row asks about something the design no longer has (house drawings, contact with the house, things put down inside, PCs). Say which decision removed it: ruled out.

Order: the rows that change what we buy or draw first, the rest after.

Facts since yesterday (all simulated):
- The wall rule failed on all three unseen houses from the street side: 0.18, 0.00 and 0.24 shown, 0.24, none and 0.25 wrong; the mark was 0.30 shown with 0.30 wrong or less. No row may say or lean on "the rule works".
- Cause found by Crane for G501 and G504: the garden wall is as high as the antennas (`docs/debate/agents/crane/why_failed.md`). Scans with antennas 0.5 and 1.0 m above the garden wall (`_over`) are running now.
- Files at home: `results/neon/raw_hollow_G50?_front_far20_pole_back10.npz` and the older G502 sides. Use the real names, `ls` first.

The old rules hold: kill line written before the number, one house is one house, 1.0 m results are method tests, simulated or calculated said in the row, the named source must hold the number, no "by the owner's order" unless it is their sentence word for word. Leave rows you do not change exactly as they are, so their ticks stay. `validate.py <Name>` at the end.

Report in 60 words at most: how many rows went to 1, 2, 3, 4, 5, 6, what is left and why, and the name of your card job.
