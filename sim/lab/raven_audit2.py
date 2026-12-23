"""Second audit fixes to my rows. Edits items.md in place."""
p = "docs/debate/agents/raven/items.md"
cc = "sim/lab/raven_copy_check.py (docs/debate/agents/raven/copy_check_aim.txt)"
base = ("20 m: on the aimed pole scans (2.3 and 2.8 m) the garden-wall copy reads, at the garden depth on lanes with no wall, -28 dB against the face in the middle lane (loudest -16) on G502 west at 2.49 m "
        "and -22 dB (loudest -13) on the front at 1.82 m, over the -34 dB limit in 100 percent of lanes (simulated; the earlier -39 and -54 dB came from unaimed scans). ")
blank = "Rule C draws none of it only because it skips 0.25 m round that depth, so that strip is unseen. "
R = {
 "P2.7.2":  ("test", base + "A plate in front of the antenna is not simulated.", cc),
 "P2.7.4":  ("test", base + blank + "No aimed scan from 4.5 and 6.0 m exists, so solving with two heights is not tested.", cc),
 "P2.7.6":  ("test", base + "A photo or laser model of the outside is not built or scored.", cc),
 "P2.7.11": ("test", base + "Its depth equals the measured garden depth, so masking that depth is used first; a fitted model is not tested at 20 m.", cc),
 "P2.7.13": ("test", base + "A window model is not redone at 20 m; the 15 to 19 dB fall was at 1 m.", cc),
 "P2.8.9":  ("test", "20 m: two men see the garden-wall copy at the same depth, -28 dB in the middle lane on G502 west (simulated, one aimed scan), so agreeing is no proof; moving the second man to catch things behind us (0.5 m for 0.5 m, calculated) is not scored.", cc),
 "P2.9.1":  ("test", base + blank + "Masking the depth also hides any real wall there; no removal figure in dB is set.", cc),
 "P2.9.2":  ("test", base + "The 14 dB target from the garden set-up is not carried over.", cc),
 "P2.9.7":  ("ruled out", "20 m: a curtain behind the antennas cannot remove the garden copy, which arrives from the front (geometry). On the aimed scans it reads -28 dB (west) and -22 dB (front) against the face, middle lane (simulated).", cc),
 "P2.9.8":  ("test", base + "No aimed scan from 4.5 and 6.0 m exists, so removal by height is not tested; the -48 dB drone figure was from an unaimed scan.", cc),
 "P2.9.10": ("test", base + "Pole height and two distances together are not scored.", cc),
 "P2.9.11": ("test", base + blank + "Average removal is not tried against this copy; at 1 m it showed 0 percent with 6 mm errors and a 10 dB screen at 0.20 wrong or less (0.52 at 0.50 wrong).", cc + "; docs/debate/agents/raven/results.txt"),
 "P2.9.19": ("ruled out", "20 m: there is no screen at 20 m; the garden copy it was meant for comes from the front at -28 dB in the middle lane (west, aimed scan, simulated).", cc),
 "P2.10.4": ("test", "20 m: aimed west scan: -28 dB at 2.49 m against -54 at 1.8 and -39 at 3.0 m (middle lanes), as a copy at the garden depth should; front -22 at 1.82 against -57 at 3.0 m (simulated). The scan with the garden wall moved by 1 m is not run.", cc),
 "P2.10.14":("test", "20 m: neither a phone photo model nor a perfect outside model is tried; the copy it would have to remove reads -28 dB in the middle lane on the west side (aimed scan, simulated).", cc),
 "P3.2.5":  ("test", "20 m: from 2.3 and 2.8 m, above the garden wall, the copy reads -28 dB (west) and -22 dB (front), middle lane (aimed scans, simulated); higher rows have no aimed scan.", cc),
 "P3.3.14": ("ruled out", "20 m: a second distance leaves the garden-wall copy at the same depth behind the face, because that depth is the garden's (calculated; no second distance was scanned). Its level, -28 dB in the middle lane on G502 west, is from one distance (aimed scan, simulated).", cc),
 "P2.7.5":  ("ruled out", "20 m: a screen at the antennas cannot block the garden-wall copy, which comes from the front, and that copy is unsolved (-28 dB, middle lane, west, simulated). Subtracting a pass with and without would need positions repeated to about 1.3 mm for 15 dB at 3.2 GHz (calculated), which is not shown for men 20 m out.", cc + "; sim/lab/raven_calc.py"),
 "P2.7.18": ("ruled out", "20 m: cancelling the face echo in hardware adds no receiver range: at 22 m it arrives at about -63 dBm, while the sender's own leak is -7 to -47 dBm for 15 to 55 dB antenna isolation, 16 to 56 dB stronger (calculated). It also leaves false walls, which arrive later than the face.", "sim/lab/raven_face_power.py; docs/debate/agents/lynx/results.txt"),
 "P2.8.5":  ("test", "Masking copy depths hides real walls there: the repeat filter deleted a real wall at 3.57 m in villa G106, about 300 of 300 columns, and it showed again without the filter (simulated, older simulator). No way to keep such a wall is shown. Settle: score any removal on a scan with a wall placed at the copy depth.", "docs/research/one-side/four_sides_2026-12-22.md"),
 "P2.8.8":  ("test", "Whether our window edges read as walls is not tested; what was seen is a copy off a coated neighbour window, 8 dB stronger and first taken for furniture or a column (simulated). Settle: score one scan with windows against the same house with plain wall.", "docs/handover/parts/upper_floor_and_false_echoes.md 3.5"),
 "P2.8.12": ("test", "Tried from 1.8 m only: one rule scored 83 percent on 37 similar villas with old edges and 3.7 of 55.4 m on G501 with corrected edges and real yard gaps (simulated, several causes). It does not show that more houses would fix it at 20 m. Settle: score on unseen houses from 20 m.", "docs/handover/parts/walls_ground_floor.md"),
 "P2.8.14": ("test", "Tried from 1 m only, before the 20 m stand: knowing the neighbour's face as wall or window gave -41.5 to -48.6 dB, missed the middle mark, and a wall lost 3.6 dB (simulated). Settle: the same on a 20 m scan.", "docs/handover/parts/walls_ground_floor.md 3.10"),
 "P2.8.18": ("test", "1 m result: opposite sides are now joined; on G502 the east and west walls were equally loud and the yard alone covered the east (simulated). At 20 m, with neighbours east and west, it is not redone. Settle: joined east and west far scans.", "docs/debate/DECISIONS.md"),
 "P2.10.17":("solved", "The moved wall control is run in the scorers. It reads 0 percent at 2.5 m in my filter runs, but not in every score: rule C on the aimed G502 west scan reads 6 percent (2.1 of 36.9 m, simulated).", "docs/debate/agents/raven/results.txt; docs/debate/agents/crane/auto/raw_hollow_G502_west_far20_pole_aim.rank3.txt"),
 "P3.1.4":  ("ruled out", "Contact with the house wall is ruled out by the owner; for reference, antennas 5 cm from the wall gave 84 percent of walls at 20 percent wrong on G502 ground floor, the best case with the true plan picking the drawing limit (simulated).", "docs/debate/DECISIONS.md"),
 "P3.2.1":  ("test", "20 m: a 0.2 m row from 20 m looks through the garden wall (two way loss about 25 dB through, assumed, 47 dB over; calculated). Nothing run shows that this loss kills the row. Settle: one 0.2 m row scan from 20 m.", "sim/lab/raven_far_p3.py; sim/lab/raven_far.py"),
 "P3.3.7":  ("ruled out", "20 m: there is no ceiling or facade to hang a rail or cable on from outside the garden wall; the walks in the 20 m scans are 12.4 m (west) and 15.6 m (front).", "docs/debate/agents/FAR.md; results/neon/raw_hollow_G502_west_far20_pole.npz and _front_"),
 "P3.3.17": ("solved", "Echo-only correction keeps people up to about 1 mm of sway at a cost of about a third of their power and fails from 2 mm (simulated, made-up house, no edges), so a parked unit needs a solid base.", "docs/handover/parts/people.md"),
 "P3.4.18": ("test", "Near walk only: 1, 2 and 3 cm rms position error kept 68, 61 and 52 percent of inner walls against 71 with none (simulated, older edges, size only indicative). From 20 m it is not tested. Settle: the same jitter run on a 20 m scan.", "docs/research/one-side/four_sides_2026-12-22.md"),
 "P3.4.20": ("solved", "Subtraction needs positions to about 1.3 mm for 15 dB and 0.75 mm for 20 dB at 3.2 GHz (calculated). Average removal is looser: at 3 mm it kept 0.79 of walls at 20 percent wrong when a screen had first taken 15 dB off the yard, and 0.46 with 10 dB (simulated, G502, 1.0 m).", "sim/lab/raven_calc.py; docs/debate/agents/raven/results.txt"),
}
R.update({
 "P2.8.13": ("test", "With the older street pole scans, garden walls under 2.53 m gave 0.53 of inner walls shown and higher ones 0.03, ten villas each, but from a rule that fell apart (0.84 false) on an old simulator. It does not show that wall height matters from 20 m. Settle: 20 m scans of one house at two garden wall heights.", "docs/handover/parts/history_before_2026-12-22.md"),
 "P3.2.10": ("ruled out", "20 m: no antenna height from 1.2 to 6 m cancels the ground for targets 0.5 m and higher: the extra ground path is at least 5 cm at 25 m, so its phase turns at least 184 degrees from 1.6 to 4.8 GHz and cannot stay opposed at every tone (calculated).", "sim/lab/raven_ground_band.py"),
})
L = open(p).read().split("\n")
for i, l in enumerate(L):
    k = l.split(" | ")[0]
    if k in R: L[i] = " | ".join((k,) + R.pop(k))
assert not R, list(R)
open(p, "w").write("\n".join(L))
