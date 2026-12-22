# Upper floor, log (all simulated)
06:01:22 Raw look, G101 back (soft): the missed wall 3.80 m from the back has marks on 70 to 93 percent of its length at all six heights. So it is heard; the rule throws it away. Suspect: lines.TRIPS (3.6 to 3.93 m), a bounce to the plot wall that cannot happen above the plot wall.
06:01:22 Raw look, street front, five villas: the "4.25 m" line sits at two depths in both rows 6.05 and 6.30 (4.35 and 4.55) and is missing at the mixed height 6.18. Looks like the ground: echo off the ground at the wall's foot in one row meets the echo from straight down in the other. To check by numbers.
06:01:37 Proved by numbers, G101: wall 3.80 m from the back has evidence 1071 (needs 600) and is cut by TRIPS, which asks 1600 at 3.6 to 3.93 m. Same cut hits f_y_front0 (508, needs 300, 5.74 m) and f_y_front1 (374, 3.75 m). TRIPS is a ground-floor bounce between house and plot wall; the plot wall is 2.7 m high, the upstairs antennas stand at 5.5 m or more. The damp was not the cause. G104 is different: evidence 447, 146, 329 and 219, so there the walls are weak (4.0 dB damp) and the far side votes against them.
06:05:33 Furniture upstairs: no scan kind fits (ROWS has foot at 0.35/0.65 only). Asked the lead for kind "upfoot": ROWS["upfoot"] = ((3.85, 4.15),), first in split(), and in the grep of tools/colab_maps_sides.sh. The generator puts three pieces upstairs per villa (two beds, one wardrobe) plus metal wall items.
06:06:30 Lead added kind upfoot. Queued 12 scans: west, east, back for G41 to G44.
06:12:11 Ground test (G41, 3 spots, traced with and without the ground, simulated; results/oneside/around/up4/ground_test_G41.txt): from the back, echoes sit at antenna height less 1.8 m (3.70, 4.00, 4.26, 4.50 m for 5.5, 5.8, 6.05, 6.3 m), level -40 to -46 dB, and are gone without the ground. That is the ground straight below the antenna. The imager draws them 0.17 m nearer (wall delay): row 6.30 gives 4.33 m, and the corner of ground and wall in row 6.05 gives 4.34 m, so the row check passes them as one wall at 4.35 m. Same antennas, same depth, every villa. The street run with ground ran out of GPU memory, repeating it.
06:22:09 Practice, 11 villas, background from the other ten: frozen rule 0.713 shown, 0.130 false marks (with my background; it leaves the street scans out). TRIPS off 0.765 / 0.126. Plot-wall copies off too 0.787 / 0.154. Lower thresholds 300/200 and far side silent beyond 7 m: 0.837 / 0.249. More walls, too many wrong ones.
06:22:09 Where the wrong ones sit: 21 of 48 are 5.08 to 5.53 m from the walked side, nearly full length, and the same depth from west, east and back of one villa (G101: 5.32, 5.32, 5.33 m). An inner wall cannot do that; an echo off the ground outside does. New idea: what all sides of the same villa hear at the same depth and antenna height is outside, so it goes into the background of that villa. No other villa needed.
06:28:51 Street run of the ground test done (up4/ground_test_front_G41.txt): with ground 4.26 and 4.52 m in row 6.05, 4.50 and 4.76 m in row 6.30; all four gone without ground. Less the 0.17 m wall delay: 4.09, 4.35 and 4.33, 4.59. The 4.35 pair and the 4.57/4.59 pair pass the row check. Cause proved for G41: the ground outside. Keep.
06:28:51 Shared-echo background, 15 practice villas: at 600/300 false marks 0.191 -> 0.107 for 0.812 -> 0.809 shown. Keep. At 300/200, far side silent beyond 7 m: 0.870 shown, 0.179 false. Next: what the leftover wrong lines are.
06:44:17 Leftover wrong lines on practice: 5.08 to 5.24 m in 9 villas (last of the ground family), G42 5.08 m is a real metal duct above the ceiling (6.66 to 6.88 m high), some copies of two walls added up (G109 7.44 m). Trying: a line at 5.0 to 5.3 m needs evidence 600 or the far side; and what the sides share counted 0.1 m either way.
06:44:17 Furniture, first look, G41 to G44 with the ground-floor score (no refit), score over 0.5: about 9 of 19 blocks stand at a real piece. Wall plan used there was the old strict one.
06:44:17 Queued west, east, back upstairs of G111 to G120 so they are traced while the rule is frozen. Not opened.
06:46:33 Practice, 15 villas: 300/200, silent beyond 7 m, shared echoes, strong line needed at 5.0 to 5.3 m: 0.870 shown, 0.136 false. Frozen v3 rule with the same background: 0.761, 0.176. Keep.
06:46:33 Floor check one storey up (upfoot maps, G41 to G44): the duct in G42 scores 0.32, 19 lines on real walls 0.43 to 0.93. One duct only, so not a tested rule. Other wrong lines score like walls: 6 of them run 0.3 to 0.4 m beside a stronger real wall. Trying: drop a line within 0.5 m of one 1.5 times as strong.
06:53:49 Twin rule on 13 practice villas: false 0.128 -> 0.101, shown stays 0.865. Keep. Frozen as up4.py, predictions in results/oneside/around/up4/PREDICTIONS.md. G111 to G120 next, once each.
06:59:25 Furniture upstairs with the up4 wall plan, G41 to G44, nothing tuned upstairs: 7 of 12 blocks right (chance 0.14), 7 of 12 beds and wardrobes. With the old strict plan it was about 9 of 19 right. Predictions for six more villas in up4/PREDICTIONS_furniture_up.md. Queued their 18 scans at 06:54.
06:59:25 G101 to G109 with the frozen v3 rule (test, scored once by tools/after_maps.sh, G110 not traced yet): 0.680 shown (0.56 old rule), 0.059 false. Prediction 1 (0.65 to 0.88) holds so far, 2 (under 0.12) holds, 3 holds already (8 of 9 better, G104 the same), 4 holds: damp 0.47, dry 0.85.
07:05:56 Lead: queue order fixed, test villas may come in until 07:40. The rule has been frozen since 06:53 (a1b6ba6469960a73).
07:25:50 Test on G111 to G120 done, once each: 0.838 shown, 0.178 false (v3 on the same scans 0.684, 0.074). False-mark prediction failed.
07:26:27 What the wrong marks of the test are (sim/lab/up4_wrong.py, uses the truth, diagnosis only): 2127 of 11585 marks are off. 1124 run 0.15 to 0.35 m beside a real wall (the same wall drawn twice), 703 lie at a metal air duct above the ceiling (main duct and side branches in G117 and G120), 300 are neither (2.6 percent of all marks).
07:26:27 Next steps, not done: (a) merge any two lines closer than 0.3 m whatever their strength, the frozen twin rule only drops a line when the other is 1.5 times as strong; (b) scans of kind upfoot on G111 to G120 and drop lines with a low foot score: G42's duct 0.32, real walls 0.43 to 0.93, one duct only. Both need new villas for a test.
07:26:27 Street scan upstairs: cause proved (ground echoes), but it is still not used in up4. Its soft maps exist for G41 to G46 only. If the antennas' rows were spaced so that no ground line of one row meets one of the other (now 6.05/6.30 and 5.50/5.80 do), the row check would drop these marks by itself; not simulated.
07:27:16 Furniture upstairs, six villas after the freeze: 13 of 20 blocks right (chance 0.10), 11 of 18 beds and wardrobes. Predictions held. Boxes for the page: results/oneside/around/up4/blocks/<villa>.json (G41 to G46, G101 to G104). G111 to G120 need upfoot scans first.
07:27:35 New brief (BRIEF99.md) read. The one-time score of up4 on G111 to G120 was already complete at 07:25, all ten, plans in up4/test. None of my jobs wait behind slot.sh any more.

## 99 % run: part A upper floor, part B damp walls
07:28:16 B first test sent to Colab: raw_level.py measures each real wall metre in the raw scan, once without noise and once noise alone. Prediction: in G112 most missed metres lie above the noise but under the other echoes (clutter), because the maps' detector works on 13 dB over the noise and 8 dB over the neighbours.
07:31:52 B, G112 raw scan, first answer: my prediction was wrong for the deep walls. Seen from its near side a wall up to 4.4 m deep stands 24 to 32 dB over the noise. The middle walls (5.7 to 9.3 m from the nearest side) stand at +4, -7, -11 and -15 dB: they are UNDER the noise, not removed by a filter (the map needs +13). So listening time is the lever to test first; it needs no new scan, only maps with less noise.
07:31:52 B, paper 1 (read through a text extract, tables are pictures): Sensors 2026, 26(9) 2693, https://www.mdpi.com/1424-8220/26/9/2693, solid ceramic brick at 1 to 6 GHz: permittivity 3.0 air-dry to 6.4 at 9 % water by mass, conductivity 0.01 to 0.25 S/m. By my sum 0.25 S/m is about 32 dB in 200 mm, far over the 1 to 8 dB the simulator adds for damp (an estimate without a source). So a soaked wall is worse than our worst villa. Paper 2, NIST IR 6055 (https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf): it soaked wood only, no block. The Tampere and PMC papers are behind a robot check: not read.
07:32:11 B next: the same scans mapped with 10 and 100 times the listening time (noise 10 and 20 dB lower), G112, G104, G101, G117, G116, G113 (dry), both floors, frozen rules. Now a side takes 12.5 s per antenna pair at 1.2 m/s; ten times is about 2 minutes a side. Prediction: G112 ground floor from 0.42 to at least 0.65 shown at 10 dB; G113 (dry) unchanged within 0.05.
07:33:02 Correction to the 07:32 line: the walk itself is 1.2 m/s, so a 15 m side takes 12.5 s in total (not per antenna pair). Ten times the listening is 0.12 m/s, about 2 minutes a side; a hundred times is about 21 minutes a side.
07:36:05 B, correction of the 07:31 line. That line used the middle value over all antenna heights. With the best height and side per metre (results/oneside/damp/raw_share.py, 8 maps), G112 has 95 % of 42 m on the ground floor and 85 % of 39 m upstairs at 13 dB or more over the noise; an ordinary depth WITHOUT a wall passes the same test in 45 %, so part of that is other echoes. Only half of the metres (0.50 and 0.51) are also over the 95 % point of the other echoes near them. So in G112 both causes count: truly noise-limited are f_y_step (+6 dB at best), f_x1 (+9), g_y_front2 (+14, just at the limit); g_x1 and g_y_front1 stand 34 dB over the noise but 24 dB UNDER other echoes at nearby depths. Longer listening can help the first group only. My 07:28 prediction was half right.
07:36:05 B, paper 3 read in the parts on loss, not all of it: arXiv 2308.10343 (https://arxiv.org/abs/2308.10343), antennas buried in concrete: 915 MHz 2.2 dB/cm dry and 3 dB/cm twelve hours after pouring; wet concrete loses 7 dB more at 2.4 GHz than at 915 MHz (10 cm deep). It also quotes 1 dB dry and 9 dB wet at 1 GHz, 3 dB dry and 35 dB wet at 5 GHz, per 1.6 cm (another paper's numbers, not checked). Direction for us: water costs more at higher frequency, so the low end of the band suffers least. Fresh concrete is not an old damp block wall. Thajudeen, Hoorfar, Ahmad, PIER B 30 (2011), walls at several wetness levels for through-wall radar, is the best match; its PDF could not be fetched (jpier, scispace), not read.
07:36:52 A, antenna height upstairs, cheap test before any new scan: the up4 rule with the scans at 3.85/4.15 m (furniture height, already traced for G41 to G46 and G101 to G104) added to the four rows at 5.5 to 6.3 m (sim/lab/up5_rows.py). Prediction: adding them raises shown by 0.03 or more and lowers false marks by 0.03; those rows alone do worse than the high rows.
07:37:29 A, rows at 3.85/4.15 m added to the high rows, 10 practice villas, thresholds of up4: shown 0.831 -> 0.887, false marks 0.050 -> 0.055. Those rows alone 0.691, 0.122. The shown part of the prediction holds, the false-mark part failed. Nearly all of the gain is one villa: damp G104 0.52 -> 0.99; the other nine change by -0.00 to +0.03. G101, G43, G46, G103 stay at 0.66 to 0.78, so antenna height is not what they lack. Not a left-out villa test of the thresholds (they were chosen on these villas), only the background is left out.
07:38:29 A, ceiling upstairs (sim/lab/up5_ceiling.py, results/oneside/damp/ceiling/up_*.json), G101 to G109, rule up4: 351 m... per villa drawn 0.52 to 1.00; every missed metre has an echo over the 95 % point of the no-wall places, except in G101 (15 m, one whole wall) and 2 % of G103. What G101, G103 and G104 miss is the same kind of wall each time: facing the street, 5.4 to 6.8 m from the back walk, seen from the back only and through another wall. The street scan would see it from the near side (5.35 m from the front) and up4 leaves that scan out. Prediction before the test on G41 to G46: with the street scan and the other sides' shared depths as background, walls facing the street go up by 0.05 or more with no more than 0.03 extra false marks.
07:38:51 A, ceiling upstairs, all 25 villas, share of real metres. G101 to G109 (353 m): drawn 0.86, missed with an echo 0.095, no echo 0.045. G111 to G120 (339 m): 0.835, 0.082, 0.083. G41 to G46 (231 m): 0.906, 0.094, 0. (Echo = evidence over the 95 % point of places without a wall, so up to 5 % of "echo" is luck.) With today's west, east and back scans the best possible upstairs is therefore about 0.92 to 1.00 shown, and 99 % is out of reach in G101, G112 and G116.
07:38:51 A, street scan as a fourth voice (sim/lab/up5_front.py), with the 3.85/4.15 m rows, G41 to G46: walls facing the street 0.88 -> 1.00 shown, all walls 0.905 -> 0.963. False marks 0.075 -> 0.133, so half of the prediction fails: G41 and G45 get one false line each. Next: what those two lines are.
07:39:46 A, the three wrong street-facing lines (G41 8.03 m, G45 2.38 m, G46 3.53 m from the street wall) are heard by the street scan alone (evidence 1511, 689, 316) while the back scan speaks against them (-281, -603, -329). Real walls: every one of the 10 has both sides positive. Rule to test: a street-facing wall needs a yes from both the street and the back scan when both are within 7 to 8 m, else much more evidence. Soft street maps for G101 to G109 sent to Colab, scans for G111 to G120 (street, and 3.85/4.15 m rows) in my GPU list.
07:39:52 B, raw scans, west, east and back only (the street scan is not in it), share of inner wall metres at 13 dB or more over the noise from the best side and height: G112 (6.0 dB) ground 0.95, upper 0.85. G104 (4.0) ground 0.73, upper 1.00. G101 (5.1) ground 1.00, upper 0.70. G117 (5.6) 1.00, 1.00. Dry G113 and G115 1.00 (3 and 4 maps so far). With 10 dB less noise: 1.00, 1.00, 0.80, 1.00, 1.00, 0.91, rest 1.00; with 20 dB less all 1.00. What lies under the noise is one wall per villa, always facing the street and 6.0 to 6.8 m from the back walk: G104 g_x0 -2 dB, G101 f_x0 -2 dB. In G112 half of the metres are over the noise but under the strongest other echoes near them.
07:43:06 A, version 5 by hand (sim/lab/up5.py, practice 25 villas, background from the others, thresholds picked on the same villas): with the 3.85/4.15 m rows where scanned (12 villas) and the street scan (6 villas) 0.895 shown, 0.132 false, against 0.849, 0.120 for up4. The one-sided rule (SOLO) hurts walls running away from the street; not adopted.
07:43:06 A, what 24 wrong lines in ten of these villas are: 6 lie 0.16 to 0.30 m beside a real wall (the place is off, not the wall), 5 real walls are drawn on through a room where the wall ends at a crossing wall (3.6 to 6.0 m too long each), 2 are the ducts (G42, G117), 11 are copies or outside echoes. Hand rules treat each case apart; the walls agent's learned score takes all of it as input, so method two is that one, one floor up: sim/lab/up6_learn.py, villas left out in groups of 5. Prediction: 0.80 or more shown at 5 % wrong, 0.65 at 1 % wrong.
07:44:14 Lead's message read: new villas G501 to G510 are the practice set now, garden wall distance per side (V.GAPS), antenna distance V.DIST; doubles first, but two real walls 1.0 m apart must survive. up6_learn.py will read both distances from the villa, and may draw lines 0.5 m apart (the walls agent's version keeps 0.9 m free, which would lose closets).
07:44:56 A, doubles explained with the marks of five walls (G105 two, G118, G119, G120): at the true depth, within 5 cm, 92 to 100 % of the wall's length has a mark at every one of the six heights; the double is the tail of the same echo, 0.15 to 0.30 m deeper with 30 to 95 %. up4 kept it because the wall itself was already in the strict plan and the double was compared only with other new lines. Fix: a new line within 0.35 m of a strict wall over half its length is dropped. Walls 0.6 m apart and more stay.
07:46:33 A, version 5 on 25 practice villas (background from the others, settings picked on the same villas): doubles merged 0.849 -> 0.860 shown, false marks 0.120 -> 0.083. With the 3.85/4.15 m rows (12 villas) and the street scan (6 villas) 0.902, 0.108. Lines cut at crossings with 20 evidence per metre 0.105; line must also be heard by the low rows (this takes out the duct in G42: 254 -> 54 wrong marks) 0.079. With lower thresholds 200/150: 0.913 shown, 0.080 false. G109 alone holds 866 of the wrong marks, it has neither the low rows nor the street scan.
07:46:33 Machine is replaced at 08:03. My code is in sim/lab (up5, up6_learn, damp_listen.sh, damp_listen_score.sh, damp_raw_level.py). Asked for G112 and G104 again.
07:47:19 B, ten times the listening (noise 10 dB lower), G112, frozen rules: ground floor 17.4 -> 23.4 of 41.9 m (0.41 -> 0.56), all of it walls facing the street (8.4 -> 14.5 of 15 m); walls running away stay at 9.0 of 26.9 m. Upper floor up4 16.3 -> 16.9 of 38.6 m, up5 25.5 -> 26.0. No extra wrong marks. Prediction (0.65) failed. The door-height maps were still the old ones. So for G112 longer listening is worth little: ten times the walking time for 6 m of wall; the rest is lost under other echoes or in the rule, as the raw levels said.
07:47:31 The laptop's .venv is gone since about 07:47 (bin and lib missing). Not removed by me. Told the lead; not rebuilt by me. Work goes on on Colab.
07:48:21 B, low band, calculated before any run (0.6 to 1.6 GHz against 1.6 to 4.8): block of 200 mm loses 9.7 dB one way at 1.1 GHz and 13.0 dB at 3.2 GHz in our loss formula, so 6.6 dB more echo for in and out; at the same antenna gain the longer wave gives 9.3 dB more. About 16 dB together for a wall right behind the outer wall, the same as 40 times the listening time. The price: depth cells of 0.15 m in air instead of 0.05 m, and antennas three times as large. It will not help a wall that lies under other echoes, and those get wider. Script ready: sim/lab/low_band.py (damp part of the loss kept the same at all frequencies, which is cautious: water loses less at low frequency). Needs GPU time on the new machine: west, back, backup, eastup of G112 and back of G104.
07:48:21 A, G112 upstairs by wall: f_x1 (6.6 m from the back, 4.9 m from the street) has no echo from the back. f_y_back1 (4.4 m from the west walk) has 39 dB over the noise in the raw scan but falls at the depth of the ground echo of the rows at 6.05 to 6.3 m, so the background table hides it. Next: predict the ground line per height (antenna height minus DIST) in place of the broad background.
07:49:05 Lead: .venv was removed by a clean-up the user ran for disk space; the lead rebuilds it. I do not touch it and use the system python3 meanwhile.
07:49:35 B, is our damp loss right? Calculated: free water (Debye formula at 25 C) mixed into the block by path length, 200 mm wall, extra loss one way at 1.1 / 2 / 3.2 / 4.8 GHz: 2 % water by volume 0.2 / 0.6 / 1.6 / 3.5 dB, 5 % 0.5 / 1.6 / 3.9 / 8.7 dB, 9 % 0.8 / 2.8 / 7.1 / 15.6 dB. So the generator's 1 to 8 dB at 3.2 GHz stands for about 1 to 10 % water, a sensible range, but its loss is spread evenly over the band while water puts most of it at the top. Limits: free water only. Salts and water bound in the pores add loss at the low end; the measured brick (Sensors 2026) is far above this model: 31 dB at 9 % by mass over the whole band. Truth lies between the two. No measured source for damp hollow block found, still an estimate.
07:49:35 B, paper 4, extract only (values are in figures): Sensors 2023, 23(10) 4616, https://www.mdpi.com/1424-8220/23/10/4616: brick takes up to 15.6 % water by mass, sandstone 6.1 %; a 0.4 to 6 GHz radar still measured through 200 to 240 mm samples; the returned band moves up as they dry, so wet walls eat the top of the band first; common salt adds loss.
08:04:01 A, street scans added for G103 to G109 (G101 and G102 did not arrive before the Colab machine went). 25 practice villas, simulated, background from the other villas, settings picked on the SAME villas, so not a left-out number: rows at 5.5 to 6.3 m + street 0.879 shown, 0.084 of the drawn marks wrong; + rows at 3.85/4.15 m + cut + feet 0.930 shown, 0.087 wrong; stricter thresholds 300/200 0.928, 0.082; one-side rule 600 0.916, 0.077. Prediction that G109 gets better with the street scan FAILED: 866 -> 980 wrong marks. Eight villas hold most wrong marks (G109 980, G105 354, G120 298, G118 292, G117 218, G41 180, G45 172, G44 143). Lowest shown: G116 0.56, G101 and G112 0.66, G117 0.75.
08:04:01 No real wall pair stands closer than 1.6 m upstairs in these 25 villas, so they cannot test whether close walls survive the merging. Made-up pairs are being run (sim/lab/up5_close.py).
08:04:01 B, one paper read in full text: arXiv 2412.08752 (penetration loss 4.5 to 15.5 GHz): 4 cm concrete slab, fitted loss 0.95 dB per GHz x f + 9.83 dB, foam, wood and glass far less. DRY only and above our band, so it says nothing on damp. Does not count as a wet-wall paper.
08:06:48 Lead: new Colab machine is up; my list is cut to 16 scans of G112 and G104 (three sides both floors, street). The door-height and foot rows are off the list.
08:06:48 A, where the wrong lines come from (25 practice villas, simulated): (1) metal air ducts, in G117 (11 m), G120 (6.6 m), G109 (about 6 m): these villas have no rows at 3.85/4.15 m, the rows that remove ducts. (2) ghosts, no wall or large thing stands there: G105 15 m, G109 about 35 m. (3) lines that run on past the end of a real wall: G118 6 m, G120 5 m. (4) marks already in the strict plan: G45 137, G120 92, G42 49. (5) one wall drawn twice 0.4 to 0.6 m apart: 26.8 m of 1304 m drawn, 22.7 m of it in G44.
08:06:48 A, new rule: the side that stands NEARER to a line may not deny it by more than 5 evidence per metre (NO=5). Same 25 villas, settings picked on them: 0.930 -> 0.928 shown, 0.087 -> 0.069 wrong (G109 980 -> 532, G105 354 -> 65). NO=15 gives 0.928, 0.069. NO=30 changes nothing.
08:06:48 A, do close walls survive the merging? Made-up pairs, not real walls (evidence of a found wall copied further in; about 150 pairs per gap): both drawn at 0.5 / 0.6 / 0.8 / 1.0 / 1.5 m: 0.85 0.83 0.82 0.81 0.75 at equal strength, 0.51 0.52 0.56 0.54 0.53 when the second is 0.3 as strong. The gap makes no difference from 0.5 m up, so the merging is not what loses them; why 1.5 m pairs are lost too is not checked. At 0.4 m a weak second wall is lost (3 of 147).
08:06:48 B, weighting the band by the loss of the outer wall, calculated ceiling (best weight against noise, from the loss curve): the scans of G112 and G104 have 3.0 dB to win over the Hann window used now, of which 0.6 dB comes from the loss itself and 2.4 dB from dropping the window, which raises the side echoes. Real water puts more loss at the top: with 5 % water by volume 4.8 to 5.0 dB, with 9 % 7.1 to 7.3 dB. Our scans do not hold that water shape, damp has the slope of dry block there, so they CANNOT show the full gain. For scale: 10 dB less noise brought 6 m of 41.9 m in G112.
08:06:48 Prediction before the run on the raw scans (sim/lab/damp_weight.py): weight = loss lifts echo over noise by 2.5 to 3 dB and lowers echo over other echoes; Hann x loss lifts noise margin by about 0.5 dB. No weight brings G112 ground from its share of metres over other echoes (about 0.5) to 0.6.
08:07:06 Prediction before opening G501 upstairs (up5, settings 200,150,0,.35,all,1,20,0, NO=5, background of the 25 older villas; west and east maps are home, their contents not looked at): 0.75 of the metres shown, 0.15 of the drawn marks wrong. Lower than on the practice villas because its garden walls, closets and windows are new to the rule. up6 (learned, fitted on the 25): 0.70 shown at 0.10 wrong.
08:11:53 B, slope of the loss of a DAMP wall over the band (loss in dB = constant x f^n). Ours: n = 0.268, from the dry block of NIST IR 6055, damp has the same n.
  Measured, table values: adobe (unfired clay brick, 2.6 to 3.3 % water, open-ended probe, 0.5 and 7 GHz), Remote Sensing 2024 16(18) 3445 https://www.mdpi.com/2072-4292/16/18/3445 , Table 2. My calculation from its permittivity and conductivity, 9 rows: n = 0.23 on average, 0.15 to 0.27. Read as a flat part plus an f^2 part, n inside 1.6 to 4.8 GHz is 0.26 (0.16 to 0.32).
  Second hand only, not read at the source: concrete 1 to 5 GHz, wet 9 -> 35 dB gives n = 0.84, dry 1 -> 3 dB gives 0.68 (cited in arXiv 2308.10343); concrete with loss tangent 0.057 to 0.064 over 0.05 to 12 GHz, so n about 1 (table in Buildings 2026 16(19) 3852).
  Limits of theory: salts alone n = 0, free water alone n about 2.
  Verdict: NOT clearly steeper than ours for a clay wall; perhaps steeper for concrete. The lead's condition is not met, so no option in the code and no G112 scans queued.
  The task of three measurements read in full is NOT met: one usable table. The adobe page was read through a page reader, not line by line. Brick paper Sensors 2026 26(9) 2693 fits ONE conductivity over 1 to 6 GHz, so it gives no slope. Virginia Tech thesis (Pokkuluri 1998, selected pages): only 0.1 to 1 GHz. Materials 2026 19(8) 1528: 2 GHz only. Electronics 2026 15(24) 6000: model values. Not reachable by a program (bot check or failed): Asp et al. Tampere, HAL hal-03340638 (water content of building materials, looks the best), Louisiana Tech dissertation, UNM note 65; DTIC is down for maintenance. I did not go around the bot checks. A person can open them in a browser.
  Weighting ceiling per slope of the damp part (calculated, best weight against the Hann window): G112 n = 0 / 0.27 / 0.84 / 1 / 2: 2.4 / 3.0 / 4.3 / 4.6 / 6.3 dB; G104 2.6 / 3.0 / 3.8 / 4.0 / 5.0 dB.
08:11:53 A, up5 with the settings picked on the other 24 villas each time, background also from the others: 0.928 shown, 0.072 wrong (25 practice villas, simulated; 7 settings to choose from; 24 of 25 times the same one). The 0.928 and 0.069 above had the settings picked on the SAME villas. Even 0.072 is a little kind: I looked at these villas while writing the rules.
08:11:53 A, up6 (learned), first pass, groups of 5 villas left out of the fit, 25 practice villas, simulated: chance over 0.9: 0.863 shown, 0.059 wrong (52 of 883 m); 0.95: 0.821, 0.035; 0.98: 0.774, 0.020; 0.995: 0.693, 0.009. The threshold is read from the same curve. Prediction (0.80 shown at 5 % wrong, 0.65 at 1 %) held. One villa left out at a time, with the threshold picked on the other 24, is running.
08:12:06 The reality agent could not be reached by name (tried reality, realism). Asked the lead to pass the damp slope on.
08:14:25 LABEL: every number above in this log (up4, up5, up6, ceilings, raw levels, listening test, made-up pairs, predictions) comes from scans with the OLD EDGES (Sionna's own edge formula, wrong sign, corrected by the lead at 08:13, sim/edge_fix.py). Nothing of up5 or up6 is frozen. The one-villa-out run of up6 goes on and is an old-edges number too.
08:14:25 The G501 prediction of 08:06 was made for old edges and stays as written; it is now scored on new-edge maps, with up5 unchanged and the background table of the 25 old-edge villas.
08:15:21 Test: G112 (damp 6.0 dB) with old and new edges, same frozen rules (lines v3 on the ground, up4 and up5 unchanged upstairs), only map kinds that both have, old-edge background in both runs. One trace each, and traces are not exactly repeatable, so a small difference proves nothing.
  Prediction: large walls hardly change, clutter and door edges get weaker, so other echoes hide less: ground 0.41 -> 0.45 shown, upstairs up5 0.66 -> 0.70, wrong metres the same or fewer.
  My scan list has the door-height, foot and 3.85 m rows of G112 back, 24 scans in all, G112 first. No 3.85 m row at the back: the old run did not have it.
08:19:26 A, up6 first pass, ONE villa left out at a time, threshold picked on the other 24 (25 practice villas, 942 m of real wall upstairs, simulated, OLD EDGES), files results/oneside/around/up6/loo:
  aim 5 % wrong: 0.842 shown, 0.049 wrong (41 of 840 m); aim 2 %: 0.775, 0.021; aim 1 %: 0.683, 0.012 (8 of 650 m), so the 1 % aim was missed by a little. The settings of the learner itself were not tuned here. The second pass (three times the work) was not run.
  Not to be compared directly with up5 (0.928, 0.072): up5 is the mean over villas in marks, up6 the sum over villas in metres. Same scorer for both is still to do.
  Not frozen. It has to be fitted again on right-edge scans.
08:36:38 A, up5 UNCHANGED on G501, RIGHT EDGES (background table from old-edge villas), scored once, simulated: 0.436 of 57.0 m shown, 0.782 of the drawn marks wrong (2405 of 3075). Prediction 0.75 and 0.15: FAILED badly. The strict plan alone is wrong in 966 of 988 marks.
  Cause, first look: full-length false lines at depths fixed by the NEIGHBOUR houses. Back neighbour at d = 6.34 m, antennas at 1.76 m: d, d - 1.76, d - 2 x 1.76, each less 0.17 m wall delay = 6.17, 4.41, 2.65 m; drawn false at 6.08, 4.42, 2.67. East neighbour at 4.85 m: 4.68, 2.92 expected; drawn 4.47, 2.82, so only near. 7.52, 10.53, 12.18 m from the east/west are not explained yet. The old practice villas had no such neighbours in my upstairs maps, so up5 never met this.
  Next: up7 = up5 + depths predicted from V.OUT (what an officer can measure) count as "cannot tell" for that side. Built on G501, so G501 is practice for it; G502 is the test. PREDICTION: G501 wrong 0.78 -> 0.35, shown stays near 0.40; G502 wrong 0.40.
08:37:44 A, up7 on G501 (PRACTICE villa, right edges, simulated, background from old-edge villas). up5 0.436 of 57.0 m shown, 2405 of 3075 marks wrong (0.782). Strict plan left out: 0.436, 1680 of 2319 (0.724). Plus neighbour depths = cannot tell (k = 1, 2; +-0.10 m): 0.420, 475 of 1094 (0.434). Keeping the strict plan spoils it: 0.651 wrong.
  Price: 0 of 57.0 m of real wall lie in a cannot-tell zone of G501. That is luck of this villa: the zones cover 0.34 of the depth seen from the east and 0.22 from the back (0.35 to 10 m), nothing from west and front. The 1.6 points lost come from evidence at the zone edges, not checked further.
  Left-over false lines, by DEPTH from the east (the 10.5 and 12.2 m of my first message were positions in the house, their depths are 4.47 and 2.82): 2.82 and 4.47 fit the neighbour (2.74, 4.50). 7.47, 3.47 and 5.42 fit neighbour + garden wall (7.55, 3.39, 5.44), 3 of the 4 lines left; 4.38 fits only the garden wall alone (4.46). Neighbour twice (7.59) misses 7.47 by 0.12 m. Far outer wall: none. WEAK evidence: these sums cover 0.32 of the depth by chance, garden wall alone 0.38. The three back lines fit the neighbour (chance 0.22 each), but also the garden wall alone (chance 0.44 each). An added sum may be used only after a test on another villa. The shielded-antenna test of the lead decides better: d - 2a must fall most.
  Second cause: the frozen line finder ignores everything nearer than 2.3 m to a side (lines.NEAR). Real walls stand there in the new villas (0.99 to 2.1 m, evidence 62 to 73 per m). NEAR 0.9: 0.553 shown, 693 of 1441 wrong (0.481). More wall and also more false lines.
08:37:44 I stopped my own waiting G502 scorer: no fitting and no looking at G502 until the lead names the antenna and the distance.
08:38:10 up7.py failed on the older villas (V.OUT is None there); fixed, the check of NEAR on them runs again. G501 gives the same numbers as before.
08:39:41 A, cost of a smaller NEAR on the 25 older villas (old edges, 939 m, simulated, settings partly picked on them): with strict plan 2.3 / 1.5 / 0.9 m: 0.924 shown each time, wrong 0.069 / 0.103 / 0.105. Without strict plan 0.845 shown, wrong 0.158 / 0.200 / 0.203. So the strict plan helps on the old villas and hurts on G501; up7 is not yet one rule for both.
  Lines nearer than 2.3 m to a side (NEAR 0.9, strict plan left out), evidence per m: G501 real 62 and 69; one at 1.92 m from the east (43 per m, 11.3 m long) is listed false, but it is 0.18 m from the real wall at 2.10 m, which is 5.3 m long: likely that wall run on too far, not checked. Old villas: 11 false lines, 24 to 73 per m, 10 of them under 60. Five of them stand at exactly 2.08 m from the front (G106, G107, G108, G109, G112): a fixed depth points to an outside echo, cause not checked.
  Candidate, NOT adopted: a near line needs 60 per m on every metre, not on average. Only 2 clean real cases, and two false ones have 57 and 59, so the limit has no margin. Needs more villas with near walls (G502 on, when allowed).
08:39:41 Lead's note on farm.py: maps from 08:14 to 08:26 may be missing. G501 was scored at 08:35 with 7 of 7 upstairs kinds soft and strict, so that score is complete.
08:55:41 Lead (08:53): all maps so far are out of date (too few rays through walls, wall seams echoed like free edges), new walking distance per side (V.DISTS). LABEL: every map-based number above this line, G501 included, rests on faulty scans. Stopped by me: the G112 edge comparison, the band weighting test, all work on older villas. No damp scans until G501 and G502 are complete. My scan list is empty. The slope study of damp loss does not rest on scans and stays.
08:55:41 Code: up5.py and up7.py now use the antenna distance of each side (background shift, ground band, neighbour copies). Check: G43 and G105 give the same numbers as before (their distance is 1.8 m on all sides). The background table still comes from the 25 old, faulty villas: no better one exists yet.
08:55:41 PREDICTION, height test (sim/lab/up_fade.py, G501 back and east, antenna pairs z and z + 0.10 m): the neighbour is 7 m high, so at 6.3 m its face is still a full mirror. Copies at 3.85 to 6.3 m equal within 3 dB; at 6.6 m 1 to 2 dB less, at 6.9 m 5 to 6 dB less (half plane: edge level with the ray = -6 dB). So a row at 6.6 to 6.9 m will NOT remove the copy; that needs antennas clearly over 7 m. Real upper walls change by less than 5 dB up to 6.6 m.
08:55:41 PREDICTION, up7 with NEAR 0.9 as it is on the NEW G501 maps (settings 2,.1,0 : two round trips, +-0.10 m, no strict plan): 0.60 of 57.0 m shown, 0.45 wrong.
08:58:32 A, HEIGHT TEST upstairs (sim/lab/up_fade.py, G501, 600,000 rays, corrected simulator, 9 antenna pairs per height at x = 2, 6, 10 m, middle value, dB under the outer wall; results/oneside/around/stand/upfade_{back,east}.npz):
  antenna height            3.85   5.50   5.80   6.05   6.30   6.60   6.90 m
  back copy d - a, 3.55 m  -31.9  -31.9  -31.9  -34.7  -31.1  -31.9  -32.9
  back copy d, 6.34 m      -34.3  -29.8  -28.4  -32.4  -32.5  -30.0  -30.1
  east copy d - a, 2.87 m  -33.0  -32.5  -32.4  -32.4  -32.0  -30.1  -33.1
  east copy d, 4.85 m      -32.8  -32.1  -32.2  -32.1  -31.1  -27.1  -30.0
  Real upper walls at their place: -57 to -75 (back, 5.46 and 6.87 m), -72 to -86 (east, 6.35 m), so 25 to 55 dB weaker than the copies. f_x_bath1b at 3.53 m lies on the copy at 3.55 m and cannot be read.
  Predictions: "6.6 m little change" held; "6.9 m 5 to 6 dB less" FAILED (0 to 3 dB between 6.3 and 6.9 m, on both sides); "3.85 to 6.3 m equal within 3 dB" held for d - a (back 3.6 dB, just over) and failed for d at the back (5.9 dB). Caution: the lead found that the simulator probably misses part of an upper edge's echo, so 6.9 m, 0.1 m under the edge, is the least sure column.
  Meaning: the rule "both heights must see it" does NOT remove neighbour copies upstairs. No row at 6.6 to 6.9 m is asked for. Antennas over 7 m were not tested.
  Depths: in the plain profile the copies stand at exactly d, d - a, d - 2a and 2d - a (east 7.72), without the 0.17 m; the maps move everything 0.17 m nearer. So in the maps only the value less 0.17 m should be needed, which would make the cannot-tell zones narrower. To be checked on the new maps, not changed now.
  Lines that DO move with the height (back 2.76 / 3.06 / 3.31 m at 5.5 / 5.8 / 6.05 m) are the ground below the antenna, height minus a. For these the two-height rule can work.

## 09:19 Order from 09:17: take the neighbour copy out (G501 back and east, high row, ground floor, small scan copies)
Waiter for G501 upstairs stopped (that floor now comes last). State of these files: right edges, 2 million rays, simulated.
Ground floor has no bathroom wall at 3.53 m (that wall is upstairs). Real ground floor test cases: east, wall read at 4.70 m next to the copy at 4.85 m (y 0 to 5 m); east, wall at 7.77 m next to the weak copy at 7.72 m (y 6.3 to 11 m). The 3.53 m case is tested with a made-up wall.
Prediction, before the code: copy falls by 15 dB with one filter per side and one number per 2 m of walk (25 dB would be needed to reach the walls at -56 dB). The wall 15 cm away comes out, a wall 2 cm away does not.

### Result (09:22, sim/lab/up_subtract.py, _test.py, _real.py; G501 only, 2 million rays, simulated)
Levels in dB under the outer wall, summed over 2 m of walk, whole band, three height pairs of the high row.
- Taking out works better than predicted. One complex number for the whole side: copies fall from about -31 to between -53 and -59 dB at single places. With the sum over 2 m, the middle place without a wall is left at -57 to -64 dB on the copy's own depth, from -33 to -35 dB. A number that changes along the walk gave nothing more in the wall test.
- The outer wall echo itself fits the copies better than its square or cube (-59 against -54 dB, and -55 against -43 dB). In this simulator the block reflects nearly alike at all frequencies. Real block may not, so the square and cube stay in the code.
- Second way, one complex number per tone for the whole side (robust mean of copy divided by outer wall echo): leaves less again, but also removes a wall that covers more than about half the side.
- Made-up walls at -56 dB, first way: seen at 6 cm or more from the copy at all wall-free places tested, except one case with 0.73 (east copy d, whole side, 20 cm nearer) (59 and 49 places at copy d-a, 23 and 26 at copy d), with the line set at the 95 % level of wall-free places. At 2 cm: 0.79 to 1.00 (back) and 0.40 to 0.48 (east) if the wall covers half the side, 0.12 to 0.22 if it covers the whole side, both at copy d-a; 0 to 0.09 at copy d. At the same depth: not reliably (0 to 0.36).
- Real walls: east hallend (7.77 m, copy at 7.72 m) comes out. Before -72 with wall and -74 without; after the second way -82 and -101, at the depth where the low row has it too. Back hall2 (6.01 m, copy at 6.34 m): 9 to 12 dB over the wall-free places at 6.04 to 6.10 m, weak. East street1 (4.70 m, copy at 4.85 m): does NOT come out. The low row, which has no copy there, shows this wall at only -67 to -70 dB, and the rest of the copy is as strong.
- Prediction: 15 dB was too low (measured 23 to 29 dB). "15 cm away comes out" failed for the real wall, held for made-up walls. "2 cm does not" held for walls along the whole side, not for all half walls.
- Mistake found on the way: band parts with faded edges give ghosts every 19 cm; the match now lifts the edges. Tones 25 MHz apart repeat every 6 m, so the depth must be cut first; my first wall table did not and is void.
- Not checked: another villa, walk that wobbles. Calculated: 1 mm of unknown wobble leaves the copy at d-a only about 17 dB lower, because its way does not change with the antenna distance while the outer wall's does. The outer wall echo's own phase gives the wobble, so it can be corrected; not built.

## 09:23 Wobble test, prediction before the run
Walk that wobbles by 1, 3, 10 mm (rms, changes over about 1 m): without correction the copy at d - a falls by about 17, 8, 0 dB; with the wobble read from the outer wall echo's phase within 2 dB of the still walk. The copy at d does not care, because its way changes like the outer wall's.
Result (09:23, sim/lab/up_wobble.py, G501 back and east, wobble added to the small copies, 4 random walks each, simulated):
| wobble, rms | copy d - a falls, as is (back / east) | corrected with the outer wall's phase |
|---|---|---|
| 0 mm | 28 / 25 dB | 28 / 25 dB |
| 1 mm | 19 / 18 | 26 / 24 |
| 3 mm | 12 / 11 | 26 / 23 |
| 10 mm | 2 / 2 | 23 / 22 |
The copy at d falls 23 / 25 dB in every case. Wobble read to 0.1 to 0.2 mm. Predicted 17, 8, 0 dB as is (a little too low), "within 2 dB" held up to 3 mm, not at 10 mm (3 to 5 dB lost).
Not covered: wobble inside the summed half metre, noise, a tilted walk.

## 09:25 Subtraction on G502: rule fixed and prediction before any G502 file is home
Scorer sim/lab/up_subtract_score.py, sums in results/oneside/around/profile/SUBTRACT_FROZEN.sha256. "Out" = middle level 6 dB over the wall-free middle and over their 95 % line, at the wall's own depth. Version 2 says "cannot tell" for walls over half the side. The pattern can now be given from outside (measured neighbour echo); left out it is the outer wall echo as before.
Correction for G501: under this rule only hallend comes out (version 1: -76 against -87; version 2: -77 against -93). Back hall2 fails (-60 against -60), my "weak yes" came from depths picked by eye. Street1 fails.
Walls within 40 cm of a neighbour copy in G502, from the plan: west step (-17 cm, copy 2d-a), east back0 (-35 cm, copy d), east step (-8 cm, copy 2d-a), back cross1 (+17 cm, copy d).
Prediction: copies d-a and d fall by 22 to 32 dB (version 1, 2 m sum) and stay at -54 to -64 dB; 2 of the 4 walls come out with version 1 (east step, back cross1), east back0 does not, west step not sure (0.4). Front has no neighbour.

## 09:26 Damp from the outer wall's own echo: prediction before the fit
Idea: the outer wall is a 20 cm slab, its back face adds a weak ripple to the echo over frequency; size of the ripple = loss there and back. Slab formula with permittivity and loss free, G501, all 12 scan files.
Prediction: total one-way loss read to 1.5 dB on the simulated wall. It gives the total loss, not damp apart from a dense dry block. At about 21 dB one way the back face is some 40 dB down, so a real rough wall hides it.
Result (09:27): the test on G501 is INVALID, not a no. The normal scans take each wall's strength at one frequency (3.2 GHz, sim/walk.py; the way inside the wall gets a slope only for passing). So the outer wall echo in our scans has no back face and no damp in its shape. The fitted losses (13 to 19 dB, permittivity 3.7 to 5.3, true 21.4 dB and 3.19) mean nothing. That is also why the plain echo fitted the neighbour's copies best.
On the slab formula alone: total loss of 10 to 18 dB is read to 0.6 dB when the unknown error of the echo is 40 dB down, 18 dB is read 1.1 dB too low at 30 dB down. Real walls are hollow, so next: solved hollow blocks (sim/lab/block_shape.py, sizes drawn as in sim/hollow.py).
Prediction before the run: one-way loss of a hollow wall whose sizes the radar does not know, read from its echo alone: error 2 dB (middle of the misses) when water only adds loss, 1.5 dB when it also raises the permittivity as measured on brick. Guessing the mean gives about 2.5 to 3 dB. Dropped if it is not at least a third better than guessing.

## 09:28 Hollow blocks, harder test: learn on one kind of damp, read another. Prediction before the run
Same kind: miss about 0.6 dB. Other kind (loss only against raised permittivity, or only the outer face wet): 2 to 4 dB, no better than guessing for the wet face. Learned on all three: about 1 dB.
Result (09:29, calculated, no scan): docs/research/problems/7_damp_walls.md. Same kind of damp: middle miss 0.6 dB (loss only) and 1.0 dB (raised permittivity) against 4.0 and 6.6 dB by guessing; predicted 2 and 1.5, too pessimistic. Another kind than learned: 1.5 to 4.8 dB, one in ten 8 to 12 dB. Learned on all three kinds: 1.5 to 2.8 dB (predicted 1).
Ten ideas written, picked 1, 4, 3. "Cannot tell" zones not built, need HOLLOW=1 scans of damp and dry villas.
LABEL: all up5, up6, up7 numbers above rest on faulty scans and are not results.

### G502, scored once (09:34; final settings, 4 million rays, simulated; results/oneside/around/profile/SUBTRACT_G502.txt, sums checked)
| Side | copy | before | version 1 | version 2 |
|---|---|---|---|---|
| west | d-a 3.41 m | -33 | -63 | -64 |
| west | d 5.65 m | -31 | -60 | -60 |
| west | 2d-a 9.06 m | -59 | -90 | -91 |
| east | d-a 2.32 m | -32 | -57 | -57 |
| east | d 4.15 m | -31 | -57 | -60 |
| east | 2d-a 6.47 m | -58 | -83 | -85 |
| back | d-a 2.56 m | -30 | -58 | -59 |
| back | d 5.85 m | -29 | -54 | -57 |
| back | 2d-a 8.41 m | -56 | -74 | -77 |
Walls (with wall against without, version 1): west step -64 against -81 OUT, but it was already out before (-64 against -71). East back0 -55 against -56, east step -85 against -83, back cross1 -55 against -56: not out. Version 2 the same verdicts.
Prediction: drop 22 to 32 dB held on copies d-a and d (25 to 30). Walls: predicted 2 of 4 with east step and cross1; got 1 of 4, neither of those. FAILED.
Net: over G501 and G502 the subtraction made 1 of 7 walls visible that was hidden before (G501 hallend), and it cleans the copy lines everywhere.

## 09:39 Garden wall copies are missing in scans; scan check
sim/lab/copy_missing.py: at 2.0 and 2.3 m the copy at GAP is missing on 20 to 99 % of plain places in G501 (2 million rays). Where present it meets the calculated -27 dB.
Laptop traces of single pairs (G501 back, 1 million rays, 3 bounces, sim/lab/copy_trace.py): copy present at -27.2 dB at 2, 3, 4, 6, 7, 12, 13, 14 m, heights 2.0 and 2.3 m, also where the scan has lost it. x = 5 m was called lost only because it hits a concrete column and my filter looked for block. Stopped on the lead's word before other settings were done.
sim/lab/scan_check.py: OK / FAULTY / NOT TESTABLE per file and row. FAULTY: G501 back, boom, east, west (all only the 2 m row) and eastlow. NOT TESTABLE: 3 m rows of G501 boom, pole, west and of G502 east, pole; 2 m row of G502 east. All others OK for the outside echoes tested.
First version of the check called frontfoot and G502 backfoot faulty: outdoor units stand in front of the wall there. Fixed, those places are left out.

## 09:41 Inside check: rule and expected share, written before any run
Expected level of the first inner wall = passage of the outer wall there and back (slab formula at 3.2 GHz, plus the loss slope over the band the simulator puts on) x inner wall echo x a/(a + p), against the outer wall echo. Expected depth = place + 0.2 m x (root eps - 1).
Counted only where: outer wall is plain block at that height (0.5 m clear of windows, doors, concrete, units), inner wall is block without door (0.3 m clear), no other inner wall in front, no furniture in between at antenna height, and no known copy within 0.3 m of the expected depth.
A SOUND scan should have at most 0.05 of the places more than 10 dB too weak, because other weak echoes can cancel a place by chance; limit for "FAULTY" 0.10.
Prediction for the scans at home: foot and low rows 0.05 to 0.15, the 2 m rows 0.1 to 0.4, 3 m rows 0.1 to 0.3.
Result (09:42), both tables in results/oneside/around/profile/SCAN_CHECK_G501_G502.txt. Outside: new FAULTY file at 4 million rays: G502 backlow, 0.85 of 91 missing. Inside, all places together (counted by hand from the rows): G501 0.24 of 295 missing, G502 0.07 of 716.
Test of the check: looking 0.5 m in front of or behind the wall, most rows call 0.6 to 1.00 missing (lowest 0.18, G501 west 3 m row, front side), so it does see walls and not clutter; weakest at G501 back.
Prediction: foot and low rows 0.05 to 0.15 failed both ways (0 to 0.67), 2 m rows 0 to 0.32 where testable (said 0.1 to 0.4), 3 m rows 0 to 0.18 (said 0.1 to 0.3).

## 09:44 LABEL "cut path list"
Every G501 and G502 number above this line that came from a scan (neighbour subtraction, wobble, both check tables, damp fit) rests on scans whose path list was full. The lead fixed it (room for 4,000,000 paths, sim/walk.py); old files in data/cut_list. Not to be quoted as results.
Watcher tools/watch_scans.sh runs the check on each new scan, one core, stops at 23:00. I read only the verdict file for G503 (SCAN_CHECK_VERDICTS.txt, no wall names) until the garden wall rule is frozen.

### Prediction for the repeated neighbour subtraction on the new G502 (frozen version, no new file opened)
Copies d - a and d fall by 23 to 30 dB, left at -53 to -63 dB, within 3 dB of the cut scans, because their 3 m rows had these copies whole. Walls: west step out again; east back0, east step, back cross1 not out (0.65 sure for each).
### Prediction for the check on the new G502
Outside: missing 0.00 to 0.02 in every row, backlow from 0.85 to 0.02 or less. Inside: all places together from 0.07 to 0.05 or less, east 2 m row from 0.18 to under 0.10.

## 10:07 Check reads the trace settings
scan_check.py: a file is FAULTY when paths_wanted is missing, a window wanted as many paths as there was room, or spec_table is missing or under 268,435,456. Tested on made-up files (good, full, small table, none) and on one old small copy with the fields added. No new scan is home yet, so not tested on a real one.
Open: sim/lab/scan_small.py does not copy these fields into the small files. Until it does, every new small file is called FAULTY.
Another miss of the check (lead, 10:06): the small duplicate table lost echoes at random and made others change; the check finds only echoes more than 10 dB too weak.

## 10:09 scan_small.py changed by the lead, G502 run held back
New sum of sim/lab/scan_small.py: b13f18d2e1d1c9491e05734fcd269618fd0dfe94bfb63463f2198bce45cad676 (it now also saves paths_wanted, spec_table, tx_per_trace and a hollow copy in profile_hollow; the lead reports S and n unchanged). The old sum stays in SUBTRACT_FROZEN.sha256; the subtraction rule itself (up_subtract.py, up_subtract_score.py, up_subtract_test.py) is unchanged.
scan_check.py: rays other than 8,000,000 = FAULTY.
The automatic run of the frozen subtraction on G502 is STOPPED. It waits for the lead's word on paths that end at the largest depth. Nothing of the new G502 was scored.

## 10:13 New scans (since 10:13, s_fix): check, waiters, predictions
scan_check.py: s_fix missing or not 1 = FAULTY. tools/watch_scans.sh and tools/run_g502_once.sh run on their own (setsid) until 23:00. The G502 run starts once, only if west, east and back pass the check and the three rule files have their frozen sums.
The predictions for the neighbour subtraction on G502 (09:44) stay.
### Garden wall subtraction, predictions before any scan of G503 or G504 is opened; same frozen rule on both, one run each
"Falls" = middle before minus middle after, copy at GAP, place by place.
- G503 (garden wall 2.28 m, only the 2.0 m pair of the 2 m row): plain wall 20 dB, windows 8 dB. One pair only, so no mixed height product. Limit for success 20 and 10: plain just reached (0.55 sure), windows not (0.35 sure they are).
- G504 (2.64 m, whole 2 m row): plain wall 22 dB, windows 10 dB (0.5 sure of 10 or more), because pairs at both heights are there.
- Copy at 2 GAP - a: 3 dB less off than at GAP in both. Real walls within 40 cm of a copy: 1 in 4 comes out that did not before.
Order 1 as control: as good at plain wall, under 5 dB at windows.

## 10:25 First new scan home: G503 west passes the check (simulated)
All settings right (s_fix 1, 8,000,000 rays, table 268,435,456, one sender per trace). Fullest window 4,419,665 paths of 8,388,608 room (53 %). Outside, 2 m row: missing 0.00 of 285. Inside: 0.00 of 78 (2 m), 0.00 of 28 (3 m). Only the verdict file and the settings were read, no wall names, no picture.

## 10:34 The 10:24 verdict above is void: old edge form
G503 west, east, back and pole (10:24 to 10:31) were made without edge_mix; the lead moved them to data/old_sheet_edges. Their verdicts are marked OLD FORM in both check files. scan_check.py asks for edge_mix = 2 (lead); 15 made-up cases rerun, all as intended. Fixed on the way: missing rays now says FAULTY where it crashed. The G502 run had started on nothing (empty log, no result file). Note: the old form passed the outside check, so that check does not see this fault. Predictions stay.

## 10:46 Two more repairs (joints, rim_pairs), scans restarted 10:45:57; predictions looked at again, no new file open
scan_check.py asks for joints = 1 and rim_pairs = 1 (lead). 21 made-up cases as intended.
The garden wall prediction as it stood (10:14): G503 plain 20 dB, windows 8 dB (0.35 sure of 10 or more); G504 plain 22 dB, windows 10 dB (0.5 sure). Both stay in the log.
New version, windows only, because no number about windows from old scans may be carried over: middle value G503 6 dB (0.25 sure of 10 or more), G504 8 dB (0.35 sure). Reason: a rim or joint echo depends on the angle, so a product of two echoes taken on straight paths fits it less well than it fits a wall; the made-up test (22 dB at windows) had no such angle in it. Plain wall, 2 GAP - a and the 1 in 4 stay.
The limit of 10 dB at windows is a target set by the lead, not taken from a scan, so it stays unless the lead changes it.
Neighbour subtraction on G502: stays; its named walls were predicted from cut scans, so 0.65 sure becomes 0.55 for each.

## 10:55 Scans paused by the lead at 10:55:06 (edges of 10 cm block walls)
No new small copy home. The G502 run is stopped before it started on anything: the check does not know the coming mark yet, so a scan without it could pass. Start it again (setsid nohup tools/run_g502_once.sh) only when the new mark is in scan_check.py and its made-up cases are run. The watcher stays on. Predictions stay, the 10 dB target at windows stays (lead).

## 11:19 Scans restarted 11:18:01 with all edge repairs; G502 run armed again
31 made-up cases on scan_check.py, 0 wrong (edge_tones and hollow_rims missing or 0 = FAULTY). Both marks are written from the real state (walk.rim_marks) and copied by scan_small.py. The three up_subtract files match their frozen sums. The G502 run traces nothing: it reads the small copies on the laptop, so no card, lock or run_window. Predictions as of 10:47 stay. No new file was home at this time.
Damp: H_hollow may be used for the loss law from this start on (lead).

## 11:32 New G503 west, east, back home (final form): settings and outside check pass (simulated)
All nine marks right in all three; fullest path list 4,680,852 of 8,388,608 (56 %). Outside, 2 m row: missing 0.00 of 285, 285, 411. 3 m row outside not testable. Inside: west 0.00 of 78 (2 m) and 0.00 of 28 (3 m), east not testable (under a copy), back 0.07 of 150 (2 m), back 3 m INSIDE FAULTY: 0.12 of 50 = 6 places, limit 0.10; the old form had 0.08 = 4 places. Reported only, cause not looked for: G503 stays closed until the garden wall rule is frozen. The damp test therefore starts on G502, not on G503.
11:32:41 LEAK by the lead: a message told this agent two wall positions of G503 (one inner wall that points away on the back side, and the depth of the hall wall). For the garden wall rule G503 no longer counts as unseen; an unseen villa must take its place, and G503 results are labelled 'two walls known'.

## 11:33 After the leak: G504 is the unseen villa for the garden wall rule
No choice leans on the two positions: garden_sub.py was last changed 09:45 and garden_score.py 10:09, both before 11:32. They are not frozen; I will not use the positions.
G504 replaces G503 as the test. Of G504 I have read only what is known from outside before a scan (walking distances, gaps and height of the garden wall), no inner wall, no scan. The G504 prediction of 10:47 counts (plain 22 dB, windows 8 dB). The G503 prediction stays written and does not count; any G503 number gets the label "two walls known".
scan_check.py, new line for walls that point away: 31 made-up cases again 0 wrong. Two new ones with a made-up wall in open G502 (west side, made-up echoes): echo missing only at that wall, 7 places, was FAULTY, is OK; the same 7 places missing elsewhere stays FAULTY (0.13 at 2 m, 0.17 at 3 m).

## 11:40 Corner echoes (short_bounces): what in my rules leans on the fault; new predictions
G502 run held (process ended by me at 11:39; it had started on nothing, no result file). The 11:18 scans are void.
No step in up_subtract.py, its scorer, garden_sub.py, garden_score.py, up4.py, up5.py, up7.py or up6_learn.py tells ground from wall by "missing in one kind of pair". Every height pair is fitted by itself or averaged with the others. Four places lean on the old echoes in another way:
1. up5.py shifted() puts the ground at (antenna height - a), straight below. The wall plus ground echo stands at root(a^2 + z^2) - a: for a = 1.57 to 3.29 m (G502) 0.2 to 1.2 m deeper, and it moves less from side to side than the rule assumes. up4/up5 also ask for the SAME depth on the other sides; at different a it is not the same. So this echo can pass as an upper wall.
2. Learned from old scans, so to be refitted: background table upstairs, the stronger limit at 5.0 to 5.3 m (BANDEV 600), thresholds of up4/up5, all of up6.
3. garden_sub.py, foot rows: the outer wall's ground partner lies 0.02 to 0.13 m behind it, inside the 0.25 m gate, but 0.01 to 0.06 m behind the copy. The square of the echo has it at the wrong place. Low and 2 m rows: partner 0.31 m or more behind the wall, outside the gate; the copy's own partner (0.16 to 0.66 m behind it) is not modelled and stays.
4. damp_read.py reads everything under 1.0 m depth, partner included (-25 dB makes about 0.5 dB of ripple). To be cut or modelled before the damp test.
up_subtract.py (frozen, unchanged): partners of the neighbour copies lie 0.45 to 1.09 m behind them, at or outside the fit window of 0.45 m. They stay in the picture.
### Predictions before any scan with short_bounces is home (old ones above stay)
Neighbour subtraction G502: copies fall 20 to 28 dB (was 23 to 30), left at -50 to -60 (was -53 to -63). West step comes out: 0.45 sure (was 0.55), because its own ceiling partner can weaken it in the high row. East back0, east step, back cross1 not out: 0.6 sure each (was 0.55).
Garden wall G502 (villa it is built on): low rows plain 20 dB, windows 7 dB; foot rows plain 15 dB, windows 6 dB. No older number for G502.
Garden wall G504 (test), 2 m row: plain 20 dB (was 22), windows 7 dB (was 8), 0.3 sure of 10 or more at windows (was 0.35), 0.5 sure of 20 or more at plain wall.

## 11:44 Ground echoes built in (made-up tests only), G502 run armed again 11:41
scan_check.py with the ceiling rule: 35 made-up mark cases, 0 wrong. The two wall cases moved from G502 west to G502 east, 2 m row: on west no place is left to judge (135 of 135 at 2 m and 47 of 47 at 3 m under the ceiling echo). East: 8 places missing only at the wall that points away = OK; 4 places missing elsewhere = FAULTY (0.36 of 33).
Side finding: on G501 and G502, west, east and back, the inside check can now judge one row in twelve (G502 east 2 m, 54 values). The others are lost to the ceiling echo or to copies. So INSIDE OK will be rare, NOT TESTABLE normal.
garden_sub.py (NOT frozen): the copy's ground echo and, in foot rows, the outer wall's own one are fitted with it. Selftest with a -25 dB ground echo, all three rows: copy falls 21 to 22 dB at plain wall, 21 to 22 in the window. Ground echo of the copy: foot 22 (20 before), low 7 (3), 2 m row 7 / 6 (0). Before the change the copy itself fell as much (21 to 22), so the gain is only in the ground echo of the copy.
damp_read.py: ground echo fitted (took under 30 min, so modelled as ordered). Made-up slabs, 4 losses x 6, echo error -40 dB, miss of the loss, middle / one in ten: foot 0.65 m ignored 1.1 / 5.7 dB, fitted 0.3 / 1.4; low 1.5 m ignored 2.8 / 9.1, cut 2.4 / 6.4, fitted 0.2 / 1.6; 2 m row no difference (ground 0.88 m or more behind). The made-up ground echo has the wall's own spectrum; real ground at a slant does not quite, so this is the good case. The reader for hollow blocks (damp_hollow.py) does not have it yet.

## 11:47 Damp in hollow blocks, redone for the new heavier blocks (calculated)
sim/hollow.py no longer has web20, so damp_hollow.py stopped; web now from the share, as there. Old numbers (0.6 / 1.0 dB middle miss) are for lighter blocks: void. New, 100 walls: 1.6 dB (loss only), 2.2 dB (permittivity too), guessing 5.1 and 8.1. Ground echo -25 dB: no harm (1.4 to 1.7 against 1.6), so nothing is modelled in this reader. damp_hollow_cross.py changed the same way, runs again now.

## 11:48 Unknown kind of damp, new blocks (calculated, 160 walls per kind)
Learned on one kind and read on another: no better than guessing in 4 of 6 cases (3.6 to 7.2 dB middle miss). Learned on all three: 2.4, 2.5, 5.0 dB; the last (outer shell wet) is worse than guessing (3.7). Warning at 13 dB: finds 0.93 to 0.97 of the heavy walls, calls 0.20 to 0.44 of the light ones heavy. So: not for correcting strengths, and weak as a warning. Table in 7_damp_walls.md. No new scan home at 11:47.

## 11:48 Decisions of the lead
Damp reader: written down as "tried, does not carry over to another kind of damp"; two open questions noted in 7_damp_walls.md, for after the garden wall rule.
INSIDE results of mixed pairs (scan_check.py) are open: the ceiling echo at mixed heights is 4 to 5 dB too strong at 2.0/2.3 and 11 dB too weak at 2.6/2.8 in the old scans (lead). garden_sub.py uses the same formula for the ground echo of mixed pairs, but only for its distance; strength and phase are fitted per pair. The self-test at -25 dB put one single echo there. Before the freeze: look at equal and mixed pairs apart on G502.

## 11:50 scan_check.py with wall, ceiling and floor together (partners)
35 made-up mark cases, 0 wrong. Wall cases: back on G502 west, 2 m and 3 m row, both right in both rows (7 places at the wall that points away = OK; the same 7 elsewhere = FAULTY, 0.13 of 114 and 0.17 of 40). G502 east 2 m right too. Rows that can be judged on G501 and G502, west, east, back: 5 of 12 (one of 12 with the rule before). Made-up walls have no ceiling echo in them, so this tests which places are judged, not the levels of partners().
Mixed pairs count again (lead). Garden wall rule: nothing changes.
For up8.py: weigh each pair by how strong a wall can be there with slab (3.5 m) and hung ceiling beside it. The hung ceiling's height is drawn per villa (2.69 to 2.90 m), so the rule may not take it from the plan: worst case over the range, or measured from the scan. The check may use the plan, the rule may not.

## 12:30 RESULT: frozen neighbour subtraction on new G502, run once at 12:30 (simulated)
File SUBTRACT_G502_new.txt; frozen sums checked before the run; west, east, back passed the check. Middle level on wall-free places, dB under the outer wall:
| Copy | before | version 1 | version 2 |
|---|---|---|---|
| west d-a | -33 | -58 (falls 25) | -65 (32) |
| west d | -31 | -58 (27) | -62 (31) |
| east d-a | -32 | -56 (24) | -56 (24) |
| east d | -30 | -57 (27) | -62 (32) |
| back d-a | -30 | -57 (27) | -59 (29) |
| back d | -29 | -48 (19) | -51 (22) |
Against the 11:40 prediction (falls 20 to 28, left -50 to -60): version 1 fits in 5 of 6, back d falls 19 and leaves -48. Version 2 fits in the fall in 2 of 6, 4 fall more (29 to 32).
Walls: west step comes out in the high row with both versions, before it did not (-68 against -71): predicted, 0.45 sure. East back0, east step, back cross1 do not come out: predicted, 0.6 sure each. So 1 of 4 walls near a copy gained, and the low row already showed that one without subtraction. The 95 % line is worse than the middle: east d-a -40, back d -43 to -46, so single places keep a strong rest.
Seen on the way: scan_check.py says INSIDE OK for G502 back 3 m with the wall 23 dB too strong. What it reads there is the outer wall's own ground echo (measured -26, -26, -29 dB at 1.11, 1.20, 1.29 m; formula 1.10, 1.20, 1.30), which lies on the closet wall's depth. The list "known" in inside() lacks root(a^2 + h^2) - a. That verdict does not count. Told the lead, not changed.

## 12:33 scan_check.py: ground echo and outdoor unit into "known", over 10 dB too strong = not judged
md5 cbaa3aff3c4ef74c2793dc42c425448e (before 35f2757acdc77d9db0ef85e41ca19b97). 35 mark cases, 0 wrong; wall cases right. New made-up cases on G502 west: a wall at the depth of the ground echo with no echo = not judged, the same wall at 4.3 m = FAULTY; a unit takes 20 values out, only along its width; 7 places 15 dB too strong are counted and left out (21 and 7 values), and 8 others missing still give FAULTY.
On the 9 small copies at home one verdict changes: G502 back 3 m, INSIDE OK -> NOT TESTABLE (all 15 values under the ground echo). Left out as too strong: G502 west 2 m 1, G503 boom 3 m 10, pole 3 m 10, west 2 m 4. After that boom 3 m and pole 3 m have just 15 values, the least that is judged.

## 12:34 Metres near the neighbour copies: rule and prediction, before the run
sim/lab/neighbour_metres.py: frozen lines.py on the new G502 maps, before and after. After = a mark within 0.35 m of a copy is dropped when the frozen version 1 takes 10 dB or more off the level there. The 10 dB is my choice, not tuned. Street scan (boom) of G502 is not home, so walls along the street are judged from the back only.
Prediction: false metres near copies before 12 m (all three sides together), after 3 m; right metres shown fall by 1 m or less. Also counted: false metres on the ground line of the outer wall, because the frozen rule takes the front's walking distance for every side when it removes that line (house_plan3.looks, A.DIST): I expect 5 m or more, not changed by the subtraction.

## 12:34 RESULT: metres near the neighbour copies, G502, one run (simulated)
Frozen rule lines.py, plain rows only, no street scan. Before -> after dropping marks where the subtraction takes 10 dB or more off:
| | before | after |
|---|---|---|
| false near copies, back | 9.5 m | 0.0 |
| false near copies, west | 4.0 m | 0.0 |
| false near copies, east | 13.1 m | 7.6 m |
| all false metres | 33.4 m | 15.1 m |
| right metres shown, of 32.6 | 5.5 m | 3.4 m |
West and east metres can overlap, so do not add them. Prediction (12 -> 3 m, at most 1 m of right wall lost) missed: twice as many false metres at the start, 2.1 m of right wall lost. Ground line prediction (5 m or more false) wrong: 0.0 m on all three sides.
Not looked into: why 7.6 m stay at east.

## 12:36 CORRECTION to "RESULT: metres near the neighbour copies": no proof that the subtraction removes false walls
I left out the control. The lead ran it at 12:35 (CUT=-999: every mark near a copy is dropped, the subtraction decides nothing; simulated):
| G502, frozen lines.py | before | CUT 10 | control |
|---|---|---|---|
| false, x | 11.4 m | 0.0 | 17.2 |
| false, y | 22.0 m | 15.1 | 21.3 |
| right, x (of 18.65) | 0.0 m | 0.0 | 6.25 |
| right, y (of 13.95) | 5.5 m | 3.4 | 3.4 |
1. In x "after" draws nothing at all, so 9.5 -> 0.0 m at the back copies comes from an empty plan. My output showed it (drawn 0.0) and I did not say so.
2. Before, all false metres come from 4 lines (x 9.0; y 6.9, 8.7, 11.1 m). One line more or less moves the table by about 10 m.
3. Dropping marks changes lines elsewhere (control: new false lines at 4.2 and 8.1 m). Lead's reading of lines.py, not tested: the background comes from neighbouring depths, and known lines hide their repeats. So lines.py is a poor measure for a subtraction.
4. The 7.6 m near the east copies (line at 11.1 m) stay in the control too: not a rest of the subtraction near a copy in the masked scans.
5. The 2.1 m of right wall lost in y are lost in the control too: they came from marks near a copy.
Stands: copies fall 19 to 32 dB, west step comes out in the high row. Open: whether that gives a better plan. My sentence "it removes false walls" is withdrawn. No repeat with boom, CUT is not tuned (lead). For the garden wall rule: judged on levels with and without a wall, limit from places without a wall, and with a control that drops everything near a copy if metres are ever counted.

## 12:57 Garden wall rule built on new G501 (2 m row, west, east, back) and FROZEN
Sums in results/oneside/around/profile/GARDEN_FROZEN.sha256. Rule: places where the outer wall echo is within 3 dB of its middle are cleaned with order 1, uneven places (windows, doors, 0.4 m around) with order 2, own numbers for each group; 2GAP always order 1. The 3 dB and 0.4 m were my first choice and not varied.
Tried on G501: about 12 variants, so G501 numbers are what it was built on, not a test (simulated, middle fall): GAP plain 19 dB, window 15; 2GAP-a 16 and 9; 2GAP 13 and 5. Order 1 everywhere (control): 19 and 8; 17 and 5; 13 and 4.
Walls within 40 cm of a copy on G501: visible before 2 of 4 (street1, street0), after 4 of 4. Control 3 of 4 (hall2 too). back0 is doubtful: 8 places, and its level rises from -43 to -36, which taking something away should do only if copy and wall had cancelled.
Wrong turn: order 3 at 2GAP put false energy behind that copy and hid street1 and street0. My guess that the ground terms did it was wrong (without them the same). The ground terms change nothing measurable on G501; they stay because the self-test needs them in foot rows.
G502 is not used: its garden wall is lower than 2 m and its low and foot rows come later. So the rule is untested for low and foot rows.
### Prediction for G504, before any file of it is home (newer than 11:40; the old ones stay)
GAP plain 18 dB (0.3 sure of 20 or more), window 13 dB (0.75 sure of 10 or more). 2GAP-a plain 15, window 8. Control order 1 at windows 8 dB or less. Of the walls within 40 cm of a copy: 1 in 4 comes out that did not before, and none that was visible gets lost (0.6 sure).
One run by tools/run_g504_garden_once.sh, rule and control together, when west, east and back pass the check.

## 13:11 RESULT: frozen garden wall rule on unseen G504, one run at 13:10 (simulated, 2 m row, west, east, back)
File GARDEN_G504.txt; all four frozen sums right, all three scans pass the check. Middle level, dB under the outer wall:
| Copy | place | before | rule | falls | control, order 1 |
|---|---|---|---|---|---|
| GAP | plain, 855 values | -26 | -45 | 19 | 19 |
| GAP | window, 129 values, back only | -16 | -31 | 15 | 11 |
| 2GAP-a | plain | -32 | -49 | 18 | 18 |
| 2GAP-a | window | -22 | -30 | 8 | 9 |
| 2GAP | plain, 648 values | -50 | -67 | 16 | 17 |
Limits: plain 20 dB NOT reached (19), windows 10 dB reached (15), but the simple control reaches it too (11). What the rule adds is at the worst window places: 95 % line at GAP -20 against -9.
Prediction: GAP plain 18 (got 19), window 13 (15), 2GAP-a plain 15 (18), window 8 (8): held. Control at windows "8 or less": wrong, 11.
Walls: not answered. The only inner wall within 40 cm of a copy (back, hall1) runs along the whole side, so no place without it is left to compare with. The rule has shown no gain in walls on an unseen villa.
What is left matters more than the fall: at windows -31 (95 % -20) at GAP. Inner walls near the copies of G501 stood at -43 to -57. So at windows a wall at a copy's depth still cannot be told; at plain wall (-45, 95 % -40) only the strongest.
G504 is used up as an unseen villa for this rule. G505 is still closed.

## 13:14 Upper antenna row (2.9/3.2 m) instead of a subtraction? Prediction before the count on G501
Question from the lead: are inner walls still seen in the row above the garden wall and above the hung ceiling? Script sim/lab/wall_by_row.py; same definition of visible as before, plus a control at depths where no wall stands.
Prediction, G501: the four walls near a garden wall copy: 2 m row 2 before, 4 after (known). 3 m row raw 1 of 4, after the neighbour rule 2 of 4. All inner walls that can be compared: 2 m cleaned about half, 3 m cleaned about a third. Control (no wall there): 10 % or less called visible in each.
13:14 Result on plain places: 3 m row 1 of 4 near garden copies, raw and cleaned (2 m: 2 and 4). Second question, before looking: only places where the 2 m row passes a window (there the 3 m row has block in front of it). Prediction: walls visible at window places, 2 m cleaned 1 in 4 or less, 3 m cleaned 1 in 3; control under 1 in 10.

## 13:15 RESULT step 1, G501: the 3 m row is not a way out (simulated, sim/lab/wall_by_row.py)
Visible, of the walls that can be compared, plain outer wall:
| G501 | 2 m raw | 2 m cleaned | 3 m raw | 3 m cleaned |
|---|---|---|---|---|
| four walls near a garden wall copy | 2 of 4 | 4 of 4 | 1 of 4 | 1 of 4 |
| all inner walls facing west, east, back | 6 of 11 | 8 of 11 | 2 of 12 | 3 of 12 |
| first in line only | 3 of 5 | 5 of 5 | 1 of 5 | 2 of 5 |
| CONTROL: no wall there | 9 of 41 | 10 of 41 | 3 of 45 | 4 of 45 |
Prediction: 3 m row raw 1 of 4 (held), cleaned 2 of 4 (got 1), all walls a third (got a quarter), control 10 % or less (held for 3 m, WRONG for 2 m: 0.24).
The copy is weaker in the 3 m row, but the walls are weaker too: street0 -69 against -56 dB, back0 -52 against -43, street2 (west) -82 against -74 (raw).
Window places (3 m row has block there): only 2 walls on one side can be compared, control 2 to 3 of 5. No answer.
**My definition of visible is too soft.** 9 of the 10 false ones lie 0.7 or 1.0 m BEHIND a real wall and are 1 to 16 dB weaker than it: the tail of that wall, not a new wall. So "comes out" in my earlier results (west step on G502, 4 of 4 on G501) means "more echo there than where no wall is in line", not "a wall at this depth". Those walls are real, but the count overstates what a rule without the plan could say. A check for a peak in depth is missing. Not changed: the frozen files keep it.
Also: levels under about -80 dB count here because the simulated echo has no noise in this count. A real radar would not have them.
Weak point (lead): the 3 m row needs antennas above the garden wall. A person with a pole or a drone can do that, a person with a box at chest height cannot.
Step 2 (rule, one run on G505) not started: the only rule G501 supports is "the 2 m row cleaned counts at every depth", which G505 would not test. Asked the lead. G505 closed.

## 13:16 up8, geometry written (calculated, no upper scan home yet): sim/lab/up8_geometry.py
How strong an upper wall can be against the wall alone, with floor slab and ceiling beside it; hung ceiling unknown (none, or 2.69 to 2.90 m over the floor), walls 1 to 9 m deep, a = 2 m:
- pairs with middle height 3.85 to 4.15 m: -3 to +4 dB, no ceiling involved
- 5.5 to 5.8 m: middle 0 to +4 dB, worst -2 dB
- 6.05 m: worst -10 to -21 dB; 6.175 and 6.3 m: worst -35 dB and lower, middle -3 to -20 dB
So for up8: 3.85 to 5.8 m may vote for and against a wall; 6.05 to 6.3 m may vote for one, but silence there says nothing.
Two sides (a = 1.8 and 3.3 m, 12 m house) put the same double bounce of a wall over the floor slab 0.54 to 0.89 m apart at 5.65 m: that can be told from a wall. Over a sheet near the antennas (4.0 m over the slab, 6.175 m under the roof) only 0.03 to 0.14 m apart: it cannot be told, but it also lies on the wall itself.
Checked: outer wall + ground gives 1.10 and 1.30 m on G502 back (scan 1.11 and 1.29). The strength formula is that of scan_check.partners(), not yet compared with an upper scan. When all sides stand equally far off, the difference between sides is gone.

## 13:17 Ceiling: how many metres of inner wall have an echo of their own? Definition and prediction before the run
Lead: step 2 skipped, G505 closed, 3 m row dropped; up8 geometry accepted, its strength formula is still not compared with an upper scan. Advice for the team (calculated): stand at different distances on opposite sides, so that a double bounce shows at different places in the plan.
Definition in the head of sim/lab/wall_ceiling.py: own peak within 0.15 m of where the wall must appear with 3 dB fall on both sides within 0.5 m; T = 6 dB over the middle and over the 95 % line of places without a wall; floor none, -70, -55 dB. The 3 dB, 0.5 m and 10 places are my choice, fixed now. T is raised on G501 only until the control is 5 % or less (plain and window together, no floor), then used unchanged on G502 and G504.
Noise floor (lead, rough, LibreVNA data sheet below 2.94 GHz): 47 to 67 dB under the outer wall at 0.4 s, 57 to 77 dB at 4 s. Limit: above 2.94 GHz the data sheet gives only 50 to 60 dB because the ports leak into each other; not modelled.
Prediction: control at 6 dB 0.12, so T about 10 dB. Share with an own echo on plain places, no floor: all 0.45, first 0.7, second 0.3, further back 0.1; at -70 dB all 0.40; at -55 dB all 0.25. Window places all 0.25, at -55 dB 0.15.

## 13:19 RESULT: inner wall metres with an echo of their own, one side, 2 m row cleaned (simulated)
T stays 6 dB: control on G501 0.027 (predicted 0.12). Used unchanged on G502 and G504. Plain outer wall, metres that can be compared:
| | metres | no floor | -70 dB | -55 dB |
|---|---|---|---|---|
| G501 | 37.6 | 0.64 | 0.37 | 0.10 |
| G502 | 23.5 | 0.40 | 0.38 | 0.28 |
| G504 | 46.8 | 0.47 | 0.34 | 0.21 |
| all three | 107.9 | 0.52 | 0.36 | 0.19 |
| first in line | 58.9 | 0.63 | 0.63 | 0.34 |
| second | 30.0 | 0.49 | 0.04 | 0.00 |
| further back | 19.0 | 0.20 | 0.02 | 0.00 |
| control, no wall | 2877 | 0.03 | 0.02 | 0.01 |
Prediction (no floor: all 0.45, first 0.7, second 0.3, back 0.1; all at -70 0.40, at -55 0.25): roughly held, second row better than thought.
Window places: 33.0 m asked, only 10.4 m can be compared, 0.00 of them with an own echo. Not enough to say more. Predicted 0.25: wrong.
At least one side (west, east or back) has it, of ALL wall metres asked, window places and places without comparison counted as no: G501 0.50, G502 0.34, G504 0.39 (no floor); 0.34, 0.32, 0.39 at -70; 0.10, 0.22, 0.25 at -55.
Not asked: walls along the viewing direction (82, 51, 93 m summed over the three sides), door gaps 32.7 m, places behind outer doors and window edges 34.2 m. Without comparison (the wall runs along the whole side): 9.0 m plain, 22.6 m window.
**The condition "own peak" does nothing.** There are about 12 peaks per metre of depth with 3 dB fall on both sides, one in every 0.3 m. The 6 dB and the 95 % line do the work. Tails: 0.45 to 1.1 m behind a wall the control is 0.042 on plain places, 0.031 elsewhere, so tails are not a big part. Stricter, tried AFTER seeing the result (the peak must be the strongest within 0.45 m): 0.46 instead of 0.52 without floor.
**A small control share is still many metres**, because there are about 40 to 50 depths per place: false against true metres, all three villas: 117 against 56 without floor, 71 against 39 at -70, 41 against 20 at -55. Stricter peak: 55 against 50, 33 against 34, 19 against 17. So a rule with only this test would draw as much false wall as real wall or more.
Limits: this is the ceiling for rules that use this level (2 m sum, one side, one row). A rule that joins sides, rows or phases could do better; the low rows are not in it.

## 13:21 Four ways of joining looks: prediction before the run (G501)
Correction of the noise floors (lead's own mistake, better link budget: 1.8 m from the wall, 1.6 to 2.94 GHz only, sum over 2 m of walk): LibreVNA noise 56 dB under the outer wall with the smallest data sheet value, 76 dB with the typical one, at 0.4 s per place and pair; 10 dB lower at 4 s. So -55 dB is the bad case and -70 dB is close to the typical one. The loss of the band above 2.94 GHz is not in it.
Measure: share of wall metres (plain) that come out when 0.3 % of the depths without a wall come out. sim/lab/wall_join.py, definitions in its head. Under 0.05 = no gain. Choice on G501 only, at most one combination, then frozen and checked once on G502 and G504. G505 closed.
Prediction at 0.3 %: today 0.20. a) 4 m of walk 0.22 (no gain). b) bands 0.28 (b1), b2 0.26. c) height pairs c1 0.24, c2 0.24 (no gain, or just). d) west and east joined 0.10 over "one of two" (the largest gain).
13:22 First run, no floor, as ordered: at 0.3 % today 0.16, a 0.04, b1 0.04, b2 0.03, c1 0.02, c2 0.01; west+east joined 0.10 against 0.07 for one of two. Nothing gains. But the limit is set by 3 places (west, x 0.7 to 0.9 m, at the house corner) that stand 30 to 44 dB over a middle far below any noise. So a second measure, decided now and before seeing it: every look cut at its noise level (today's look -70 dB; one band +6 dB, one height pair +4.8, 4 m of walk -3).
Prediction for it: today 0.35, a 0.35, b1 0.30, b2 0.25, c1 0.30, c2 0.35, west+east joined 0.05 over one of two.
13:24 RESULT, four ways of joining, G501 only, simulated, plain wall metres shown at 0.3 % control (24 of about 8250 control places, 2.4 m; joined west+east 9 places, 0.9 m):
| look | no floor (as ordered) | floor -70 dB | floor -55 dB |
|---|---|---|---|
| today | 0.16 | 0.24 | 0.01 |
| a 4 m of walk | 0.04 | 0.12 | 0.03 |
| b1 mean of bands / b2 second lowest | 0.04 / 0.03 | 0.03 / 0.01 | 0.01 / 0.01 |
| c1 height pairs / c2 3 m row adds | 0.02 / 0.01 | 0.04 / 0.03 | 0.02 / 0.01 |
| better of west and east (base for d) | 0.07 | 0.18 | 0.02 |
| d west and east summed | 0.10 | 0.21 | 0.02 |
No gain of 0.05 anywhere, so no combination, nothing frozen, G502 and G504 not run.
Predictions: b, c and d were wrong (I expected gains of 0.04 to 0.10), a was right only in "no gain"; it makes things worse.
Checked afterwards, NOT part of the ordered measure (chosen after seeing that 3 corner places set the limit): places nearer than 1.2 m to a house corner left out. a, b, c stay below today (no floor 0.12 to 0.13 against 0.20; -70 dB 0.02 to 0.13 against 0.27). d: no floor 0.60 against 0.36, but at -70 dB 0.26 against 0.24. So d helps only without noise, and only with the corners left out.
At -70 dB today's look shows 0.57 of the first walls and 0.00 of the walls behind them, at 0.3 %.
Limits: one villa; the 0.3 % limit hangs on few places; the plan is used for the delays; noise is a hard cut, not random noise.
Script sim/lab/wall_join.py (FLOOR=-70 for the cut).

## 13:29 Wall strength rule without the plan (new job from the lead)
Lead's numbers checked, same scripts, all agree. Added metres at 0.3 % (true of asked / false): floor -70: G501 7.4 -> 13.0 of 37.6 / 2.5; G502 4.3 -> 4.8 of 23.5 / 3.0. Floor -80: G501 3.8 -> 11.9 / 2.5; G502 5.4 -> 5.1 / 3.0. At 1 %, -70: G501 11.7 -> 13.0 / 8.4 -> 6.2; G502 5.0 -> 7.3 / 10.0.
Step 1, loss from the scan itself. K = level a first wall would have at the outer wall's own distance = 2 x loss + echo of an inner wall - echo of the outer wall. One number per villa. From long level echoes (ridges at one depth, 1.5 m or more along the wall), copies of garden wall and neighbour left out (their places are measured outside), spreading taken off, then the value where most metres lie.
Prediction: error G501 under 3 dB, G502 about 4 dB (fails), because G502 has 5.8 m of wall on a neighbour copy and 4.1 m in the tail of the outer wall.
13:29 Long echoes looked at (G501, G502, compared with the true K -43.5 and -37.5): the most frequent value lies 9 to 14 dB under the true one (clutter), the strongest ones are mostly copies. No good as an estimate. Method changed before scoring it.
New way: the outer wall's echo has two parts, outside face and inside face. The second comes 0.2 x root(eps) = about 0.36 m later and went through the wall twice. Second over first gives the two-way loss, without looking into the house. K from the slab formula, with a usual inner wall (eps 3.5, sigma 0.075, fixed for all villas).
Prediction: error under 3 dB on both, every side alone within 5 dB.
13:31 Inside face fit (sim/lab/wall_loss.py), first run: error +8.8 dB G501, +4.3 dB G502, single pairs -8 to +16 dB. Prediction wrong. What is left after the fit is -22 to -40 dB, the inside face itself about -43 and -38 dB. Next: where the rest sits.
13:31 The rest is the outer wall's echo with one touch of the ground, at root(a^2+h^2)-a: 0.58 to 0.63 m on the back sides, 0.9 m on the near sides (seen: rest climbs to -19 dB at 0.63 m on the backs, the same at all places). Its place is known from outside. It goes into the fit with its own strength. Last try on this road.
Prediction: middle error under 3 dB on both villas, single pairs within 6 dB.
13:33 STOPPED at step 1: the outer wall's loss is not found within 3 dB. Rule not built, nothing frozen, G504 not run, G505 closed. Simulated; error of K in dB:
| way | G501 | G502 |
|---|---|---|
| value that most long echoes fit (within 3 dB), copies left out | -11.5 | -16.0 |
| the same, strongest 10 % of them | -8.7 | -7.5 |
| inside face of the outer wall, first fit | +8.8 | +4.3 |
| the same with the ground echo in the fit | +9.7 | -3.2 |
| fixed value -36.6 (middle of 40 other generated villas, G601 to G640) | +7.0 | +1.0 |
Single fits with ground echo: G501 +6.3 to +11.9, G502 -6.8 to +8.2. My predictions (under 3 dB) were wrong, for the long echoes on G501 and for both fits.
A fixed value cannot do it: over the 40 villas K runs from -47.0 to -25.9, only 0.40 of them within 3 dB of the middle, 0.70 within 6 dB.
Why the fit fails: the inside face is 43 dB (G501) and 38 dB (G502) under the outside face, what the fit cannot explain is at -27 to -34 dB on G501 and -35 to -41 dB on G502. On G501 all nine fits err the same way, so something steady is missing in the model; not found what.
The long echo limits (1.5 m, 3 dB, 0.25 m from copies) were set after looking at the echoes, so those rows are no blind test.
Files: sim/lab/wall_loss.py (fit), sim/lab/wall_rule_maps.py (level maps, ready for steps 2 and 3).

## 13:38 Decide per wall, not per place (new job from the lead). LOSS KNOWN in every number of this section
Step 1 (filter what lines4_echo draws): not possible yet. Walls agent: G502 not run yet, G501 not planned at all; the score covers G502 to G505, to be written to data/err/v8_score/score_clean1_band0.json. Not started by me.
Step 2, sim/lab/wall_pieces.py. A place is + when one side has an echo within B dB of the strength of a wall there (walls in front from the rule itself) and it stands T dB over the usual level of that depth (all places); - when a side should hear a wall over the noise and hears less than that; else unknown. Pieces: at least so long, at least a share of + among the places that can tell, door gap up to 1.0 m. Nearest first, then everything behind is worked out again. Settings on G501 only: the most metres shown minus metres wrong at -70 dB.
Control: the ordered swap moves a one-side wall to the mirrored place, it does not remove it. So the drawn pieces are counted against the mirrored walls too: what fits neither is clutter.
Prediction, -70 dB: G501 0.25 shown, 0.25 of the drawn wrong; G502 0.15 shown, 0.50 wrong, so the kill limit is hit. -80 dB: G501 0.35 / 0.30, G502 0.20 / 0.55. Clutter in the swap: 8 m per villa.
13:38 Settings chosen on G501 out of 72: B 6, T 3, LEN 2.0, Q 0.5 (0.7 and 0.85 give the same): 12.5 of 55.4 m shown, 0.0 wrong of 11.7 drawn. LOSS KNOWN. Sums in profile/rule/PIECES_FROZEN.sha256. Now G502 once.
13:39 RESULT, LOSS KNOWN, simulated, no front side, wall score (0.3 m). Kill limit hit on G502 (over 0.35 wrong, under 0.30 shown). STOPPED: G504 not run, G505 closed.
| villa, floor | shown | drawn wrong | swap: drawn, of it clutter alone |
|---|---|---|---|
| G501 -70 (settings chosen here) | 12.5 of 55.4 m (0.23) | 0.0 of 11.7 m (0.00) | 12.9, 3.3 m |
| G501 -80 | 16.9 (0.30) | 9.0 of 24.8 (0.36) | 26.0, 12.3 m |
| G502 -70 | 7.4 of 32.7 m (0.22) | 15.0 of 22.4 (0.67) | 22.9, 15.5 m |
| G502 -80 | 7.4 (0.22) | 23.6 of 31.2 (0.76) | 31.0, 23.4 m |
Prediction: kill limit hit, right. G501 shown 0.25 (came 0.23), wrong 0.25 (came 0.00). G502 shown 0.15 (0.22), wrong 0.50 (0.67). Swap clutter 8 m: came 3.3 and 15.5.
Looked at afterwards, G502 -70: 3 of the 6 false pieces (7.9 of 15.0 m) lie within 0.2 m of a known garden or neighbour copy (those depths are 0.11 to 0.22 of all). On G501 3 of the 4 true pieces lie there too. Without all three false ones about 7.2 of 14.6 m would still be wrong (0.49). So false echoes on G502 do come as long straight pieces of 2 to 3.6 m, at wall strength.
Silence of the opposite side does not help as it stands: a true G501 wall (y 10.45) is silent over 4.0 m from the west, because the walls in front of it there were not found.
Step 1 still open: no drawn walls of lines4_echo exist.

## 13:43 Bright spot on G502 west at 5.5 m: real or a tracer fault? (new job from the lead)
Limit (lead, fixed before): scan step from 4.0 to 5.5 m at least 10 dB larger than the full field's step in two or more of 3.3, 4.2, 6.3 m = tracer fault. sim/lab/spot_west.py. Main field number: with inner walls minus without, receivers 0.3 m beside the sender; scan: 1.6 to 2.4 GHz part, single places, neighbour taken out. 
Seen in the plan BEFORE the run: at 5.56 to 5.86 m a concrete column stands in the outer wall, and an oven at 4.86 to 5.46 m, 0.53 to 1.12 m deep, up to 0.9 m high. The column is in the field (both runs, so the difference drops most of it), the oven, ground, ceiling and neighbour are not. So a hit of the limit shows only that something outside the flat model makes the spot; it takes the path list to call it a fault.
Prediction: field step within 5 dB of zero at all three depths; scan step +10 to +15 dB at 3.3 and 4.2 m, +5 to +10 at 6.3 m, so the limit is hit in 2 of 3; the path list then shows furniture or the column's edges, no ray without loss.
13:45 Scan side read: step after neighbour taken out +14.8 / +3.5 / +1.8 dB at 3.3 / 4.2 / 6.3 m (before: +6.3 at 3.3). Found in the plan: the neighbour's west wall has a coated window at 4.57 to 6.37 m, 1.0 to 2.2 m high. The bright strip is 4.7 to 6.3 m. The full field has no neighbour, so it cannot show this. Test on ALL ground floor windows of the neighbours in G501 and G502, prediction: copies at d-a, d, 2d-a at least 6 dB stronger in front of a window than elsewhere, on at least 4 of 5 sides.
13:45 RESULT neighbour windows (sim/lab/neighbour_windows.py, simulated). Step in front of a coated ground floor window against plain neighbour wall, copies d-a / d / 2d-a:
G502 west +8.0 / +8.0 / +17.8 dB, east +7.5 / +7.1 / +16.2, back +7.6 / +7.9 / +17.8. After the neighbour is taken out: +24.4 / +25.5 / +28.2, +15.4 / +19.1 / +20.2, +20.8 / +13.8 / +29.2: the plain wall's copy goes, the window's stays at -29 to -32 dB (d-a, d).
G501 east +0.1 / +0.1 / +13.8, back -0.2 / +0.3 / +20.1 (garden wall 2.57 m, higher than this row, hides the neighbour; 2d-a still shows). West has no neighbour.
Prediction (6 dB on all three copies on 4 of 5 sides; I counted 5 sides): FAILED as written, 3 of 5; all 3 of G502.
Reason fits: coated pane sends back nearly all, block about 11 dB less (one face, eps about 3.1); two touches in 2d-a, twice the step.
False pieces of G502 -70 dB in front of such a window (by the plan): y 2.55 and 4.15 from the west 1.8 m each, y 13.50 east 0.7, y 9.80 east 0.9, x 7.85 back 1.0, y 2.20 none: about 6.2 of 15.0 m.
13:50 4.31 m piece: idea radar, neighbour, garden wall, neighbour, radar: depth 2d - g - 2a = 4.33 west, 2.56 east, 1.58 back. Prediction before the look: a peak within 5 cm of it in front of the windows on all 3 sides, at least 8 dB over the plain wall.
13:51 RESULT bright spot (simulated; table v10/spot_table.txt). First reading of the field was wrong: source pulse (2.4 ns) not taken off, all depths 0.36 m too deep; corrected in spot_west.py, saved fields unchanged.
Step from 4.0 to 5.5 m, scan (neighbour out) minus field (inner walls only, receivers 0.3 m beside): 3.3 m +14.8 - (-5.7) = +20.5; 4.2 m +3.5 - (-4.5) = +8.0; 6.3 m +1.8 - (+7.2) = -5.4 dB. One of three over 10: LIMIT NOT HIT, no tracer fault by the rule. With all receivers to 1 m (side number) 32.8, 10.5, -3.4: two of three. The field is at -110 dB at 4.2 m, so its step there means nothing. The limit is therefore a weak judge; the cause decides.
CAUSE: neighbour's coated window, 4.57 to 6.37 m along, behind the radar. Copy depths 3.41, 5.65, 9.06 m. No trace with paths was made, none needed for this.
4.31 m: path neighbour, garden wall, neighbour = 2d - g - 2a = 4.33 m; peak at 4.32 m, 15.9 dB over plain wall in front of the window. East 2.58 (expected 2.56), +8.2, but 2.32/2.33 copies near; back 1.59 (1.58), +7.5. Prediction (8 dB on 3 sides) missed on the back. Likely on west, not proven.
2.71 m: garden wall copy 2GAP-a = 2.74 m, single places only +2 dB in front of the window; stands out only in the 2 m sum.
Prediction before the job: limit hit in 2 of 3: wrong. Furniture or column edges as cause: wrong. No ray without loss: nothing found that needs one.
903245da5cc822eb  sim/lab/spot_west.py
8880badff5eaf111  sim/lab/neighbour_windows.py

## 13:55 Second walk with the antennas turned to the neighbour (new job from the lead)
Read in full: Verschuur, Berkhout, Wapenaar 1992, Adaptive surface-related multiple elimination, Geophysics 57(9), 1166 to 1177, DOI 10.1190/1.1443330, copy at https://basin.earth.ncu.edu.tw/Course/SeminarII/ (folder abstract2014_1). A multiple = data times surface reflection times data, summed along the line (eq. 7, 11); one slow factor per frequency fitted by least energy (6 points); missing places next to the source spoil it, they were filled in (p. 1172). Their warning fits us: without the right strength and source it "will never work satisfactorily on real data", so a real radar needs a calibrated strength or one fitted number.
Checked first: the scans have a true strength. r of the own wall = -10.9 dB in all bands with one fixed wavelength (3.2 GHz) in the antenna constant, slab formula -10.6 to -10.9. So sim/lab/turned.py predicts both copies WITHOUT a fitted number. The back of the antenna is 20 dB down in all scans (jobs.py sets FB_DB 20), not 30.
Made-up test (Kirchhoff, window in a plain wall): 31 / 25 dB less at N-a / N. Turned walk 2, 5, 10 mm off in distance: 11 / 10, 4 / 3, -1 / -3 dB less; with one fitted number per copy and height pair 23, 16, 10 to 12. 2 cm along: 28 / 26.
LIMIT (lead): at 4.8 to 6.1 m the rest at N-a (3.41 m) and N (5.65 m) at least 10 dB under today's removal, middle of the places; a made-up wall loses at most 2 dB; under 5 dB: stop; between: one correction. MAIN VERSION, fixed now: no fitted number. Beside it: one number per copy and height pair.
PREDICTION for the scan: 12 dB better than today at N-a, 8 dB at N (window top at 2.2 m and garden wall top at 1.96 m are not in the model and matter more at the longer distance), so N misses 10 narrowly. Made-up wall loses 0.0 dB without a fitted number, over 2 dB with one when it runs along the whole side.
  11cfb2de435aff65  sim/lab/turned.py
  0cd3e53fd2c0d36c  sim/lab/around_turned.py
13:59 Before the scan was home: turned.py changed and frozen again (3f60d76b1df01d1f). (1) false wall at the other copy depth added for a made-up 3 m wall (lead). (2) prediction limited to 0.45 m round each copy, as today's removal. Reason: a dry run with a MADE-UP turned walk (window -0.4 dB, block -11 dB, face flat) against the real normal scan of G502 west raised the depths without a copy by 12 dB. That dry run showed me real G502 west values: with one fitted number the made-up neighbour left -43 / -38 dB (today -31 / -32), without one it made things worse (-25 / -25). So I know that a fit helps there. Main version stays: no fitted number. The fit counts as 6 settings (2 copies, 3 height pairs, one complex number each).
Added prediction: false wall at the other depth more than 40 dB under the made-up wall without the fit. Mark to beat (walls agent, whole side, not the window places alone): middle -48.6, 90 % level -41.5 dB at N-a.
A pass counts only as "works on a building villa" (lead).
14:05 Card slot given by the lead (14:03). The reading runs once on Colab with the frozen turned.py (upper_turned_read.sh), because the laptop is taken by the wall score.
14:13 Lead asked whether turned.py uses 30 dB for the antenna's back: no, BACK = 10^(-20/20) since the first version, FB_DB 20 written in its head. Nothing changed, sum the same.
14:13 Turned scan not traced yet: 11 GB free, but the lock was always taken by the people runs, which stand in line for it while my job only tried every 10 s. Own waiting job replaced by one that stands in line (upper_turned_line.sh). Trace settings unchanged.
14:18 RESULT turned walk, G502 west, frozen turned.py (3f60d76b1df01d1f), read once on the laptop (the Colab copy of the same reading is a second look at the same file). Trace 792 pairs, 208 s, all marks right, path list 3.7 of 8.4 million. Simulated. Middle of the places 4.8 to 6.1 m, N-a / N:
as scanned -27.6 / -27.8; today -31.1 / -32.4; MAIN, no fitted number -34.8 / -30.3 = 3.7 better / 2.1 worse; with 6 fitted settings -44.9 / -37.9 = 13.8 / 5.5 better, but a made-up wall loses 8.2 to 16.0 dB.
LIMIT (10 dB) MISSED, under 5 dB: STOP by the lead's rule. Prediction 12 / 8: wrong. Made-up wall 0.0 dB lost, false wall at the other depth -59 to -62 dB: as predicted. "Over 2 dB with the fit": right.
Second walk off by 2 / 5 / 10 mm, no fit: N-a -31.1 / -27.2 / -23.5, N -29.1 / -26.9 / -24.0; 2 cm along -34.7 / -30.3. With fit: -44.9 / -42.8 / -37.9 and -37.8 / -37.6 / -35.6; 2 cm -45.2 / -37.9.
Diagnosis afterwards, no rule changed: what the prediction misses is nearly alike over the bands (within 3 dB) and in front of the window and beside it, but goes with the antenna height: N-a -3.5 / -0.9 / +1.1 dB, N -5.0 / -3.9 / +0.7 dB for pairs 2.0-2.0 / 2.0-2.3 / 2.3-2.3 m, phase +16 to +20 and -19 to +33 degrees. Fits the garden wall's top at 1.96 m, 4 cm under the lower antennas (height is not in the model). Not proven.
The turned walk reads the window at -5 dB, not 0: its top edge is at 2.2 m, between the antenna heights.
14:20 Lead's decision: turned second walk CLOSED. Failed, likely cause garden wall height, not proven. Neighbour copy depths stay "cannot tell" from that side. The Colab reading is byte for byte the same as the laptop reading.
14:20 NEW JOB: count of where the false echoes come from (G501, G502, G504; west, east, back; 2.0/2.3 m row; 15 strongest per villa with no true wall within 0.3 m).
14:22 FALSE ECHO COUNT, prediction before the pick and before any trace. Lead: copies of garden wall and neighbour 40 %, bounces between own walls 25, edges 15, ground and ceiling 10, rest 10.
  MINE (by number, 45 places): garden wall and neighbour copies 65 %, ground or ceiling 10, edges 10, furniture and stairs 6, bounces between own walls 4, corner 3, not explained 2. Reason: an echo that goes twice through the outer wall pays about 40 dB, an outside copy does not, so among the STRONGEST places outside paths must win.
  Fixed rule of the pick (sim/lab/fake_spots.py): raw scan, 2.0/2.3 m row, whole band (Hann), pairs within 0.1 m of the place, mean power of the three height pairs. Highest points in depth, 1 to 9 m, no ground floor inner wall (doorways count as wall) within 0.3 m of the depth where it must appear (place + delay in the walls in front) and 0.3 m beyond its ends. Greedy from the strongest, next one at least 0.5 m along or 0.2 m in depth away. 15 per villa over the three sides together. Rank = dB under the outer wall.
  Known weakness, said before: 0.5 m along the walk lets one long copy fill many of the 15 places. So I also give the number of separate depth lines.
14:29 PICK done, before any trace. Checksums: G501 7a5c99237cb74bec, G502 cb40fae3fbf8ad0c, G504 79cb5fa051fb8f7f; script 24c047258f31c365. By strength most of the 45 places are the garden wall's first copy at its known depth, 8 to 24 dB under the outer wall.
  So a SECOND LIST is fixed now, also before any trace (fake_spots2.py, spots2_*.json): the same rule, but all copy depths of second_distance.py left out (within 0.2 m). It asks what covers walls outside the known copies.
  MY PREDICTION for the second list: wrong turns of the known copies (slanted, edge of garden wall or neighbour, windows of either) 40 %, edges of own windows and doors 20, ground and ceiling 10, corners 10, furniture and stairs 10, bounces between own walls 5, not explained 5.
90f06264c871dbff  sim/lab/fake_spots2.py
739c57737ec77ec0  sim/lab/fake_paths.py
14:30 first trace job sent
  second list cf16cd049ab08584 G501
  second list b565e1c3c2cd7ae0 G502
  second list 0abd60b9efe48ed4 G504
15:06 FIRST TEN of G501 on both lists (simulated; fake_paths.py, table fake_table.py). Traced picture value against the scan: -83 to -151 dB, so the same scene. Paths found add up to it.
  Ordered list: 10 of 10 garden wall copy (house, garden wall, house) at its known depth, middle 40 dB over a wall. Mostly the coated own window as the mirror.
  Second list (known depths left out): garden wall copy by the ground 4 (window, ground, garden wall, window; depth 2.66 m), ground or ceiling 4 (ground and own wall 1.14 m; ground and window edge 1.00 to 1.04; ground and AC unit 1.24), garden wall 2 (side garden wall and the house end 1.10; street gate 3.20). Nothing of the 20 went into the house.
  The 2.66 m is sqrt((a+g)^2 + h^2) - a with h = 2.3 m: calculated 2.66. Ground and own wall sqrt(a^2 + h^2) - a = 1.14: calculated 1.14. Both depths can be known from outside and are missing from the list of copy depths.
15:07 Lead: first list stops (10 of 10 is clear), second list ten places each in G502 and G504, third list after the shell scan of G502 is home. His 0.70 (true walls free of known copy depths) is TOO HIGH, ground depths were not counted; no recount, the rule it belonged to is closed (my recount stopped before a result).
  THIRD LIST, prediction before I have seen any shell scan. Lead: inner wall with garden wall, ground or neighbour 45 %, furniture 25, ceiling and slab 10, edges of inner walls and doors 10, rest 10.
  MINE: furniture and stairs 35 %, inner wall with garden wall, ground or neighbour 20, ceiling and slab (upper floor too) 20, edges and corners of inner walls and doors 15, bounces between own walls inside 5, not explained 5. Reason: furniture stands in every room and its first echo costs the same way through the outer wall as a wall's, while the others pay one more reflection.
15:08 THIRD LIST, rule frozen before any shell scan of a whole side is home: fake_spots3.py 34efb6204bffd670. G502 west, east, back, even walls (H) in scan and shell; same picture, same spacing and same "no inner wall within 0.3 m" as list 1; at least 6 dB louder than the shell (its loudest within 0.10 m, never under -70 dB); order = how much louder; first 10. Classes: fake_table.py <folder> inside (furniture, people, stairs each by themselves).
  Waits for the small copies of the three sides in profile_shell (walls agent), then picks and traces by itself.
16:10 third list picked, spots3_G502.json 71cb627601f6894f, zero check before: scan as its own shell gives 0 places.
16:10 Second list, G502, 10 places (simulated): ground 7 (outside door and ground 1.10, wall and ground 1.0, AC unit and ground 3.16), garden wall and gate corner 1 (5.07), neighbour copy twice between door and neighbour 1 (8.24), and 1 with no path near the depth. That one (back, x 0.0, 6.48 m) is the garden wall ACROSS THE STREET, 25.21 m from the back wall, seen past the side of the house: the scan's 8 MHz tone step repeats every 18.74 m of depth, 25.21 - 18.74 = 6.47. A real radar with 8 MHz steps would show it too; 4 MHz steps move the repeat to 37.5 m.
16:15 STOPPED for the handover: upper_fake_trace3.sh and upper_fake_trace4.sh ended by id, list 3 without a result (6 of 12 sender positions), G504 of list 2 without a result. Part written: docs/handover/parts/upper_floor_and_false_echoes.md
