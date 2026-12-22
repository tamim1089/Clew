# Sources for one_day.md (paths under docs/debate unless shown)

| row or line | number | kind | source |
|---|---|---|---|
| kit | LibreVNA USD 529; antenna LP0965 USD 116; small kit USD 1,471 | page prices | agents/heron/items.md P11.9.2; agents/heron/receivers.md; docs/research/one-side/G_buy_list.md |
| 1, 2, 10 | drift under 1 dB | assumed | agents/seal/first_test.md |
| 3 delay | 21 to 30 cm outer block extra path (G502, G503); walls read 12 to 26 cm deep after the code's own removal | calculated; simulated | agents/otter/real_yard.md |
| 3 loss | 13 to 15 dB band mean; 6 to 16 dB at 2.4 GHz | others' measurements, read by us | agents/bat/items.md; agents/seal/block_2g4.md |
| 3 kill | 10 to 40 cm, 5 and 10 cm spread | chosen before the test | this plan |
| 4 | 0.41 to 0.54 m | calculated | agents/otter/real_yard.md |
| 5 predicted | 13 to 30 dB (two passes of measured block loss) | calculated | agents/seal/block_2g4.md |
| 5 simulated | 34 to 52 dB under outer wall, six inner walls, better side | simulated | DECISIONS.md |
| 5 limit | 46 dB floor under the outer wall; walls read 7 to 26 cm deep, window 0 to 35 cm | simulated, tonight's rule | sim/lab/claude_wall_rule.py (sha256 93b79533...); NIGHT2.md |
| 5 third test | 6 dB over the look past the wall end; 15 cm taken off is our code's outer wall delay | chosen before the test (mine) | agents/seal/items.md; agents/otter/real_yard.md |
| 6 | 3 to 21 dB | calculated | agents/things/items.md P5.1.1 |
| 7 | 2 to 8 dB | calculated | agents/things/items.md P5.2.5 |
| 8, 9 | 10 dB sitting; standing 12 dB better; 1 microwatt | calculated | agents/seal/first_test.md; agents/bat/items.md P6.2.8 |
| nothing bought | 19 dB kill | calculated | agents/seal/block_2g4.md |

Two warnings. The 46 dB floor was set on three practice houses and passed on two others, all simulated; an earlier limit of 32.5 dB failed. The full rule also asks a wall to be within 7 dB of the house's loudest inner echoes, which one wall pair cannot test. Also: in simulation an inner wall behind another inner wall is no louder than the clutter beside it.
