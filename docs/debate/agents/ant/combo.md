# Ant: radar-weighted plan vote (tested tonight, simulated, not usable yet)

Join: the plan library (200 plans) plus each wall place's own echo.
Instead of picking one plan, every plan votes where inner walls are. A plan that fits the radar better gets a bigger vote. The library gives shape, the radar says which shapes to believe.

Test: G501 to G505 ground floor, true plan left out, settings fixed before the first run.

Right metres out of 50 m drawn (summed):
- radar alone, 0.5 m pieces: 0.0
- vote without radar: 10.0
- radar-weighted vote: 19.5
- with the other generator's plans: 4.5 without radar, 10.0 with it

Out of 100 m drawn, weighted vote times own echo: 32.5 (same generator), 14.5 (other). Without radar: 20.0 and 8.5.

Verdict: the radar adds something, about double the no-radar vote. It is still 61 to 80 percent wrong, and at 10 m per villa it loses to no radar in 1 of 5 villas (same generator). Do not draw these walls.

What would make it work, untested: the same vote on maps with the yard echo removed, where the radar's own evidence is better (P1 found 0.00 to 0.18 wall score from that).
Expected: over 25 of 50 m right with other-generator plans (my guess).
Kill: under 25.
Cheapest test: rerun sim/lab/ant_vote.py on screened maps, under 2 laptop minutes once the maps exist.

Files: sim/lab/ant_vote.py, vote_output.txt, vote_other_output.txt.
