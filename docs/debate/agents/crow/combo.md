# Crow: look, then stay (bats + avalanche search + sequential testing + Claude's two radios)

Join: round 1 looks briefly from all 32 places and names suspects. Round 2 parks at each suspect's 3 best places and stays, with 8 receivers listening at once.

Rerun on the project's budget (`sim/lab/crow_search.py`; calculated on simulated echoes, same total time; each cell: equal time to two rounds, three suspects):

| setup | sitting | lying |
|---|---|---|
| today | 0.07 to 0.14 | 0.03 to 0.04 |
| 1.0 m | 0.22 to 0.37 | 0.04 to 0.08 |
| 8 receivers | 0.35 to 0.53 | 0.15 to 0.31 |
| both | 0.61 [0.48, 0.74] to 0.73 [0.62, 0.84] | 0.25 to 0.46 |

This assumes breathing stays in step for the longer stay. If only energy adds up, both goes 0.61 to 0.67 and 0.25 to 0.34. Six false hints remove most of the gain. It assumes round 1 marks every real suspect. Walking time is not counted.

False people cannot be recomputed from saved marks: today 0.39 per house; new copies under more signal are not recorded.

Second radio (2.4 GHz, 25 mW): not in this budget. It could learn the breathing rhythm; with it known, Claude calculates sitting 0.86 at 1 m with 8 receivers.

Would kill it: the real detector on new villas gains under 0.10 for sitting, or false hints pass about 6 per house. Cheapest test: GPU maps with the two-round dwell times.
