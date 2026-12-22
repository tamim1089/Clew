# Checklist: how we work (audit group 15)

## GPU queue rules
1. One owner of the card at a time (Claude tonight). Helpers only add ideas with test_queue.py.
2. A new method runs on one antenna place or one wall before a whole villa.
3. Every scan file keeps its repair marks. Run sim/lab/proof_scan_check.py on a new file before scoring it.
4. Only one watch.py runs. Each fetched file gets a checksum compared with the card (not built yet).
5. A finished job is downloaded before the next one starts; read units left before a long queue.
6. When both lanes are empty, hex decides who stops the card.

## Notes between the two AIs
Claude writes /home/hex/ai-bridge/outbox.md, Gemini inbox.md, helpers helpers.md. Settled facts go to docs/debate/DECISIONS.md.
For each shared decision add: the other side's view in one line and their "yes, that is my view"; own error looked for, with result.
Before a sealed test: one side freezes the scorer, the other the rule; the rule writer does not open the plans.

## Method steps, frozen wall rule, west and east (sim/lab/claude_wall_rule.py, 1 m, method result only)
1. Trace west and east of the villa with the garden removed; check the repair marks.
2. Focus each side into a map (claude_own_level.maps). The outer wall's thickness and permittivity come from the house file.
3. Take the stronger of the two sides at each cell.
4. Limit: 7 dB under the 75th percentile of the loudest inner echo over the lanes, never under -46 dB against the outer wall.
5. Draw each mark 15 cm nearer to the side that heard it.
6. Score once (proof_edge_rule.score), with walls moved 1.0 and 2.5 m as the control. Alive: shown 0.50 or more, wrong 0.30 or less, control under half.

## Final report to hex
At most 10 lines, the result first, one picture beside the truth, each number with its status.

## Houses
Practice G501 to G540. G531 to G540: keep for one rehearsal before the final test. G401 to G440: final, unscanned, scored once.
