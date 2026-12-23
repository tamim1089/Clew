# Raven checks Lynx, every solved or ruled out row (41)
P3.5.3 | ok | redid c/(2 x 3.2 GHz)=4.68 cm and c/(2 x 8 MHz)=18.74 m
P3.5.8 | ok | redid c/(2 x 4 MHz)=37.5 m
P3.5.13 | ok | redid 0.25 s / (401 tones x 32 pairs)=19.5 us; 10 log 8=9 dB; paper.md line 11
P3.6.6 | ok | DECISIONS.md line 42 says hex ruled contact out
P3.6.7 | ok | done.txt line 22
P3.6.10 | ok | DECISIONS.md line 46
P3.6.13 | ok | DECISIONS.md line 46
P3.6.17 | ok | DECISIONS.md line 49
P3.7.2 | ok | results.txt lynx_pairs block
P3.7.3 | ok | results.txt lynx_pairs block; missed bodies 5+3=8
P3.7.7 | ok | TEAM.md line 43 (touching the house is ruled out); the evidence file should be TEAM.md
P3.7.8 | ok | TEAM.md line 43; same remark on the evidence file
P3.7.16 | wrong | walls.md line 214: delays are 29, 42, 56 cm for one, two, three walls. 29 cm is the delay with one wall, not the step. The step is 13 to 14 cm with 17 to 26 cm spread (0.6 and 0.5 spreads)
P3.7.17 | ok | walls.md line 214; spreads are 4.3 to 6.5 dB
P3.8.1 | ok | results.txt overload block
P3.8.2 | ok | redid 14-6=8 dBm, minus 15 and 55 dB = -7 and -47 dBm
P3.8.10 | ok | redid 25.1-6.0=19 dB and 8.1-6.0=2 dB from results.txt
P3.9.2 | ok | opened TDRA V5.0 PDF, 25 mW radiodetermination row is on page 12
P3.9.3 | ok | same PDF: 100 mW WAS 2400 MHz, 100 mW at 24.05-24.25 GHz, 500 mW at 10.5-10.6 GHz; that high bands do not pass block is not from this PDF
P3.9.5 | ok | redid 10 log(25 mW/1 uW)=44 dB, minus 19 dB
P3.9.7 | ok | people.md line 127 (made-up house, older edges); say for still people
P3.9.8 | wrong | people.md lines 56 and 160: 69 of 144 used -8 dBsm bodies and the old movement, to be quoted only so. Current numbers in TEAM.md: standing 73/109, sitting 12/107, lying 3/108
P3.9.13 | ok | results.txt places table
P3.9.14 | ok | results.txt places table
P3.9.16 | ok | redid 25 mW x 120 s=3 J; ratio 25000
P3.10.7 | weaker | results.txt: the borrowed list beat the even route on G501 at 16 (0.50 v 0.44) and G502 at 8 (0.56 v 0.44). Holds: no steady gain
P3.10.10 | ok | results.txt, 120 s plus walking is the assumption
P3.10.19 | ok | results.txt places table
P4.1.1 | ok | DECISIONS.md lines 35-36
P4.1.18 | ok | DECISIONS.md line 24; claude_p1_score4.py counts inner walls only
P4.2.1 | ok | redid 0.2 x (sqrt 3.5 - 1)=17.4 cm
P4.2.2 | wrong | numbers 17, 26, 35 cm are right, but there is no 35 cm match window: claude_p1_score4.py takes a hit within 20 cm and a wrong beyond 30 cm, so the problem is worse
P4.2.3 | ok | redid 15 deg case, 2.5 cm
P4.2.4 | weaker | 1.7 cm is right; the window is 20 cm, not 35 cm
P4.2.5 | weaker | -6 and +5 cm are right; the window is 20 cm, not 35 cm
P4.2.6 | ok | redid 0.2 x (sqrt 5.24 - sqrt 3.5)=8.4 cm
P4.2.7 | weaker | Gaussian phase formula; a sum of N places cannot lose more than about 10 log N dB, so 31 dB needs over 1000 places. 5 mm advice holds
P4.2.9 | ok | redid 5 m x tan 0.5, 1, 2 deg = 4, 9, 17 cm
P4.2.15 | ok | geometry; corners with the ground set aside
P4.2.16 | ok | half the grid step
P4.2.18 | ok | 8.7 cm per wall and 5 m x tan 1 deg / 5 = 1.7 cm per metre

## Bee's 20 m rows, checked by Raven (reran sim/lab/bee_farplan.py on the G502 west pole file 23:06, all plan numbers match; recomputed bee_far_rows.py by hand)
| P7.3.16 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.3.17 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.3.18 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.3.19 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.5.1 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.5.2 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.5.3 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.5.6 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.5.13 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.5.16 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.5.19 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.5.20 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.6.1 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.6.8 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.6.10 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.6.13 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.6.15 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.6.16 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.6.18 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.6.19 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.7.17 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.8.9 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house

## Otter block 3 (20 m), checked by Raven: reran sim/lab/otter_far_rows.py; Lynx had checked none of it
P2.4.10 | ok | recheck: 20 m, redid -20 -2 -4.8 = -27 dB
P2.4.11 | ok | recheck: 20 m, redid -21 dB (shape rule good to about 6 dB)
P2.4.13 | ok | recheck: 20 m, face-to-face reflection of eps 4 is -10 dB twice, so 20 dB a round
P2.4.14 | ok | recheck: 20 m, redid -1.2 against -5.1 dB
P2.4.15 | ok | recheck: 20 m, reran script, mirrored ray meets the garden wall below its top; 21.8 dB is the script's block figure
P2.4.17 | ok | recheck: 20 m, first Fresnel zone diameter at 22 m is 2.0 m
P2.5.1 | ok | recheck: 20 m, geometry re-argued, script figures match the row
P2.5.2 | ok | recheck: 20 m, geometry re-argued, script figures match the row
P2.5.3 | ok | recheck: 20 m, reran, edge loss 15 and 22 dB; this is better than my own "no copy from a pole"
P2.5.4 | ok | recheck: 20 m, geometry re-argued, script figures match the row
P2.5.7 | ok | recheck: 20 m, geometry re-argued, script figures match the row
P2.5.8 | ok | recheck: 20 m, geometry re-argued, script figures match the row
P2.5.14 | ok | recheck: 20 m, geometry re-argued, script figures match the row
P2.5.17 | ok | recheck: 20 m, geometry re-argued, script figures match the row
P2.6.1 | ok | recheck: 20 m, reran script, range -21 to -40 dB matches
P2.6.2 | ok | recheck: 20 m, geometry re-argued, script figures match the row
P2.6.3 | weaker | recheck: 20 m, foam at the antennas still cuts the rear lobe, which makes the -21 to -40 dB copies of things behind (P2.6.1); say not needed because two distances do it, or keep as test
P2.6.4 | weaker | recheck: 20 m, same: a curtain would cut the rear lobe; the reason for ruling it out is that two distances are cheaper, not that the yard moved
P2.6.5 | ok | recheck: 20 m, reran script, car at 3 m -21 dB
P2.6.9 | ok | recheck: 20 m, geometry re-argued, script figures match the row
P2.6.10 | ok | recheck: 20 m, geometry re-argued, script figures match the row
P2.6.11 | ok | recheck: 20 m, redid 0.8 dB
P2.6.12 | weaker | recheck: 20 m, from 6 m the angle down to a 1 m target 5 m inside is atan(5/27) = 10.5 deg and to the floor 13 deg, not under 10; conclusion may hold, wording wrong
P2.6.15 | ok | recheck: 20 m, 35 cm at 3.2 GHz resolves about 15 deg, paths are 5 deg apart
P2.6.16 | ok | recheck: 20 m, geometry re-argued, script figures match the row
P2.6.17 | ok | recheck: 20 m, geometry re-argued, script figures match the row
P2.6.20 | ok | recheck: 20 m, redid 2 h / R: 23 and 54 cm

## Wolf's 7 rows (04:01)
P6.5.8 | weaker | recheck: 20 m, 40 log10(27/6) = 26.1 dB holds (calculated). "Only radio power or listening time pays it back" leaves out antenna gain and a second unit; Owl's numbers move a lot with the antenna.
P6.5.10 | ok | recheck: 20 m, same geometry written again (sim/lab/raven_wolf_check.py): best 2 of 6 places hold 85 %. The number is not printed by the cited wolf_far.py or far.out, so cite a file that shows it.
P6.5.11 | weaker | recheck: 20 m, 4.7 dB reproduces, but it is best of 6 and 12.5 dB was best of 32: best over average cannot pass 7.8 dB with 6 places, so the two do not compare and "because all look the same way" is not shown.
P6.11.11 | ok | recheck: 20 m, Wolf's 23:15 ray test in the channel: 2.19 dB against a limit of 1 dB; no later pass found (channel, NIGHT.md).
P6.12.1 | weaker | recheck: 20 m, 83.5 MHz gives 1.80 m (calculated). That is the width of one echo, not the position error: peak fitting and two sides crossing can do better. Say "not shown", not "needs a much wider band".
P6.12.2 | ok | recheck: 20 m, own random marks within 1.5 m on the five plans: inner wall in between in 18 of 100 (row says 19). Cite a file that prints it.
P6.12.12 | ok | recheck: 20 m, no far people trace has passed the ray test in the channel or NIGHT.md up to 04:01.
