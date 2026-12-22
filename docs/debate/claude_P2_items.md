# P2 item statuses, DRAFT by Claude, 2026-12-22 19:33. Gemini's five edits of 19:54 are in. Not signed.
P2.s.i = section s, item i of `problems/p02.txt`. "Waits" = decided by the four scans at 1.0 m or by the 3D wave solver. All numbers simulated or calculated.

**1 Sources behind us**
- 1.1, 1.8 garden wall and neighbour house, front to front path: waits (screen).
- 1.2 to 1.7, 1.9, 1.11: test. Taken out together with 1.1 and 1.8 in `no_ext_bound`, never ranked one by one.
- 1.10, 1.12 to 1.20: test in a real yard. Not checked one by one in the model.

**2 Sources between us and the house**
- 2.1 bare ground: test. It stays in `no_ext_bound`, so what is left there shows its harm.
- 2.2 to 2.20: test in a real yard.

**3 Sources on the house itself**
- 3.1 to 3.4: follows P3.
- 3.5 to 3.20: follows P3. A screen behind us can't touch them.

**4 Paths that fake an inside depth**
- 4.3 house, garden wall, house, and 4.8 neighbour by way of our own wall: settled as the main paths (-25 and -17 dB on G502 east, inner wall -35 dB). Cure waits.
- 4.1 garden wall hit from behind: settled for 40 dB of antenna shielding (falls 20 dB from 20 to 40 dB).
- 4.9 folding at 18.74 m: test (4 MHz step, Gemini's proposal, not rerun by Claude).
- 4.11 bounces between radar and wall: waits. The screen adds its own at -36 to -38 dB at 1.0 m (2D). Tilted 20 degrees Gemini gets -45 dB for the 1.2 m screen, at a cost of 3 dB of shade; the 2.0 m screen stays at -37 dB.
- 4.15 inner wall copied by the ground: test.
- 4.18 side lobes in range: settled for the full band with one Blackman-Harris taper (Gemini). Claude's repair filter for the old four-band maps failed its own check and is dropped.
- 4.20 grating lobes: settled for a 4 x 4 array in 35 cm. Second beam of -2 dB at 45 degrees at 4.8 GHz.
- the rest: test.

**5 Marks that could give the outside away**
- 5.1, 5.2 delay against distance: dead for the front to front path. Its depth is the same from any distance. Alive for the screen's own echo (4.11), which moves with our distance while inner walls stay (Gemini).
- 5.6 polarisation order: dead for flat walls (84 dB under the normal channel, a -45 dB leak kills it).
- 5.18 strength that follows the back lobe: dead for the front to front path, works for 4.1.
- 5.14 changes when a screen is put behind us: waits. Best mark if the screen works.
- 5.16 seen from one side only: test (opposite sides joined).
- the rest: test, low priority.

**6 Ways to stop it at the source**
- 6.1 front to back ratio, 6.2 metal plate behind the antenna: settled. Needed for 4.1, no use against 4.3 and 4.8.
- 6.3, 6.4 foam or curtain behind us: waits. This is the shared first choice.
- 6.6, 6.7, 6.8 contact with the wall: dead, ruled out by the owner.
- 6.13 circular polarisation: test. Only crossed polarisation was checked.
- 6.14 narrow beam by an array: test with a real array pattern. The -56 to -65 dB row is withdrawn by Gemini.
- 6.19 finer tone spacing: test, see 4.9.
- 6.5, 6.9 to 6.12, 6.15 to 6.18, 6.20: test, only if the screen fails.

**7 Ways to learn it and subtract it**
- 7.5 scan with and without the screen: waits. Follows the screen for free.
- 7.6 simulate the outside and subtract: settled as not enough at the old distance. Even the exact outside gives 0.18 at 20 % wrong on four sides.
- 7.3 two distances: dead for the front to front path, alive for the screen's own echo, same reason as 5.1.
- the rest: test, only if the screen fails.

**8 Why earlier tries failed**
- 8.6 foam at 2 m: settled. Too far and too small (2D: 1.2 m at 1.83 m drops 19 dB, 1.2 m at 0.5 m drops 49 dB).
- 8.18 opposite sides never joined: settled, joined since P1.
- the rest: settled as history. No new work.

**9 How much is needed** (four sides of G502, old distances, 20 % wrong)
- 9.1 to 9.3: settled for the yard alone. 20 dB gives 0.00, 30 dB 0.26, 60 dB 0.23. 10 dB gives 0.00 too. None of the amounts tried reaches 0.30. This holds for the old far scans with four bands only.
- 9.4 one lying person: follows P6 (people).
- 9.6 by the antenna alone: settled, 0 dB on 4.3 and 4.8.
- 9.7 by the screen alone: waits.
- 9.13 weight: settled by the maker's sheet, 5.8 kg for 1.2 x 1.2 m of AN-77. A lighter or folding screen, for officer or drone: follows P3.
- 9.5, 9.8 to 9.12, 9.14 to 9.20: test.

**10 Tests that settle it**
- 10.3 outside removed, house kept: done at 1.0 m, east and west: 0.76 at 20 % wrong, 0.00 with the yard. With the yard lowered by 20 dB 0.73 (`claude_p2_blend.py`). Front and back next.
- 10.12 screen with edges: next, 3D wave solver.
- 10.17 moved wall, 10.19 no radar: part of every score.
- 10.20 G503 to G505 without a change: after the screen passes.
- 10.13 real yard with one plate: hex, needs hardware.
- the rest: test, only when a result asks for it.
