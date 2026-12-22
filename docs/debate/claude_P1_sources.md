# Sources for P1: is the inside of the house in the echoes at all?

Read on 2026-12-22. The question has three possible answers for each inner wall: **missing** (its echo is too weak to use, even with everything else taken away), **buried** (it arrives but stronger echoes cover it), **thrown away** (it arrives loud enough and our own steps lose it).

How I read: the text of every source below, taken from the PDF or the web page. I did not look at the figures, so a number that exists only in a figure is not here. Our own numbers are all simulated.

**What I could not find:** a measured level in dB for an inner wall standing behind an outer wall. No source I could open prints one. The papers most likely to have it are in the "not read" list.

## Sources

### A. Kepler: planting fake planets in real data (far from radar)
- **Link:** https://arxiv.org/abs/2010.04796 (Christiansen and others, 2020)
- **Read:** full text with appendix.
- **Status of the numbers:** real measured star data, with artificial planet signals added. The search program then runs unchanged.
- **Numbers:**
  - 146,295 stars got one planet signal each, 45,281 were found again (sec. 3 and 4). Many were planted too weak on purpose, so that the curve runs from 0 % to 100 % found.
  - Share found is drawn against planted strength, and a curve with a top level is fitted. Top level for the clean set: 97.31 % (sec. 5).
  - Top level 97 % where the noise has little structure, 90 % where it has much structure, at the same average noise (sec. 4.2).
  - Measured strength over planted strength: middle value 0.95, spread 0.15. Part of the loss comes from the search grid (sec. 3).
  - Later checks throw away a further 0.05 %, 1.3 % and about 12 % of planted planets, one figure for each group of checks (appendix, p. 12).
  - Stars full of false signals did not lose more planted planets (sec. 5). The authors call this a surprise and cite another study in which several signals in one star did lower the share found.
- **What it gives us:** a way to count. Low strength and not found means too weak or buried. High strength and still not found means we throw it away. Planting at an early and at a late step shows which step loses it.
- **Where it breaks:** a planet only dims the star, so adding it is nearly exact. A real inner wall also shadows what is behind it, delays it and makes extra bounces. A simple added echo leaves all that out. The paper also says that share found tells nothing about false alarms. Those need their own count.

### B. Seismology: how much of the picture is free to change
- **Link:** https://hilst.mit.edu/wp-content/uploads/2017/05/2012_jgr_117-b03301.pdf (de Wit, Trampert, van der Hilst, 2012, doi 10.1029/2011JB008754)
- **Read:** full text.
- **Status:** measured earthquake travel times (over ten million), linear calculation.
- **Numbers:**
  - They change the picture in ways the data hardly feel, and keep every picture that fits within the data error.
  - With 0.1 s allowed error, the sign (faster or slower than average) is fixed for only 65 % of all picture cells. It is about 60 % for the weakest cells and 80 % for strong ones.
  - Two pictures that fit equally well give temperatures of -400 to +500 K and -2000 to +2500 K (sec. 5.2).
  - Checkerboard tests are "of limited diagnostic value" (p. 1). Testing two rival pictures against each other says more.
- **What it gives us:** a rule for "proven". A wall counts only if it is there in every house that fits the scan within its real error. All other walls are drawn as unknown.
- **Where it breaks:** their problem is linear and has rays from all round the Earth. Ours has bounces and shadows, and only the sides we walk. The answer depends strongly on the assumed error, and ours comes from the yard and the wall model, which we do not know well.

### C. US Army lab: whole building in a simulator
- **Link:** http://web.archive.org/web/2018id_/http://www.dtic.mil/dtic/tr/fulltext/u2/a571740.pdf (Dogaru, Liao, Le, "Three-dimensional Radar Imaging of a Building", ARL-TR-6295, 2012)
- **Read:** body text, p. 1 to 39. Public archive copy, because the official site blocked the download.
- **Status:** **simulated only**, with noise added to the finished picture.
- **Numbers:**
  - House of 10 x 7 x 2.2 m, outer walls of 20 cm brick, one inner wall of drywall, four people, furniture (p. 2). No yard, no garden wall, no neighbours.
  - Ground radar 4 m from the front wall, 16 antenna heights from 0.5 to 2 m, a 23 m path with a step of 5 cm, 0.3 to 2.5 GHz (p. 4 and 6).
  - At a picture signal to noise ratio of 40 dB the inner wall and the back wall are only partly there (p. 34). At 30 dB another part of the inner wall and two of the four people are gone (p. 34). The ratio is taken against the average power of everything detected (p. 16).
  - Reasons given for the gaps: shadows of people and furniture, and waves bent by an uneven path (p. 34).
  - The authors expect field data to be much harder to read (p. 38).
- **What it gives us:** even with one brick wall, no yard and an ideal radar, one side shows an inner wall only in pieces. So part of our loss should be expected before any yard clutter.
- **Where it breaks:** solid brick and drywall, where we have hollow block. It gives no dB level for the inner wall. The 10 dB step is random noise, while ours is structured clutter.

### D. Physics of information in waves
- **Link:** https://arxiv.org/abs/2309.00010 (Hüpfl, Russo and others, 2023)
- **Read:** full text with methods and supplement.
- **Status:** theory, a microwave experiment and simulations. Marked for each number.
- **Numbers and facts:**
  - Theory: information about a wall's position is created only where matter changes when the wall moves. Without absorption it is conserved on the way (eq. 5). Lossy material removes it (eq. 34).
  - Simulated: 96.3 % of the energy goes to one end of a channel while 98.4 % of the information goes to the other end (p. 8). Loud and informative are different things.
  - Simulated, one dimension: all information about the position of a slab comes back in the reflection. The wave that passes through carries none (p. 9).
  - Measured: field maps at 6.45 GHz around a 2 cm metal block among 25 plastic rods show the information leaving from the faces that move (p. 6). No measured percentage is given.
- **What it gives us:** a yardstick for each side of the house: the change in the scan when a wall moves, squared, over the noise. It also says that reflection is the right place to look for wall position.
- **Where it breaks:** the noise there is random. An unknown yard is not random noise, and one unknown can hide another even with no noise at all. The formula is for one unknown at a time.

### E. How many independent numbers a scan can hold
- **Link:** https://arxiv.org/abs/1505.00886 (Khankhoje and Shah, 2015, a tutorial that derives again the results of Bucci and Franceschetti 1989 and Bucci and Isernia 1997)
- **Read:** full text with appendices.
- **Status:** derived, checked by simulation.
- **Numbers:**
  - The field scattered by an object of radius a holds about 2ka independent numbers, where k is 2 pi over the wavelength. Example: a of 2 wavelengths gives 26 (sec. III).
  - The number of useful directions to light it from has the same limit. The material makes no difference, only the size does.
- **What it gives us:** a limit on how much more walking can add, and the step size below which nothing is gained.
- **Where it breaks:** a flat, two dimensional case with antennas all round the object. It gives no number for one side only, which is our case, and nothing about clutter.

### F. MIT Lincoln Laboratory: people behind real concrete
- **Link:** https://www.ll.mit.edu/media/6271 (Peabody, Charvat and others, 2012)
- **Read:** full article.
- **Status:** measured on test walls built outdoors, plus a range model.
- **Numbers:**
  - Measured: people 10 m away behind 20 cm of solid concrete stand more than 15 dB above the clutter floor, 2 to 4 GHz, radar 6 m from the wall (p. 68).
  - Taken from another report and used in the model: 90 dB two way loss for that wall (p. 66).
  - Measured: behind the 20 cm wall a person is found reliably only when walking, and sometimes when standing (p. 70).
- **What it gives us:** a real radar received echoes from behind a heavy wall.
- **Where it breaks:** it subtracts one frame from the next, which removes everything that stands still. An inner wall would vanish too. So it says nothing about inner walls in a still scan.

### G. Room layout from corners, in a test chamber
- **Link:** https://asp-eurasipjournals.springeropen.com/articles/10.1186/1687-6180-2014-31 (Chen and others, 2014)
- **Read:** full text. The formulas were lost in the web copy.
- **Status:** measured in an echo free chamber.
- **Numbers:** 3.8 m path, 5 cm step, 2 to 4 GHz (sec. 2). Two metal cylinders added two false corners out of five and gave a wrong layout. A rule that walls run straight and at right angles removed both (sec. 4).
- **What it gives us:** corners where walls meet the floor can carry the layout when wall faces are weak.
- **Where it breaks:** the outline was known, the scene was a single small one, and there was no yard. No dB, no position error. The authors write that in practice some corners will not be seen.

### H. One side, two slanted views
- **Link:** https://pmc.ncbi.nlm.nih.gov/articles/PMC5038719/ (Jia and others, 2016)
- **Read:** full text through the Europe PMC service. Some symbols were lost.
- **Status:** **simulated only**.
- **Numbers:** four outer walls of 10 cm, no inner wall, 2 GHz centre, 460 MHz wide, 32.6 cm depth resolution (sec. 4.1). Each view shows two of the four corners, and both views together show all four (sec. 4.2).
- **What it gives us:** from one side, slanted views catch corners that a straight view does not.
- **Where it breaks:** an empty box with no inner walls and no yard. It does not touch our case directly.

## Links between them, each with a check on scans we have

Files: `results/oneside/around/profile_shell/`, G502, sides west, east, back, front. They hold the complex depth profile in four bands, not the raw tones. Raw tones exist for the east side only (`results/neon/standoff_G502_east_S1_cp_wide.npz`).

**1. A with our heard count: one axis for all three answers.** Plant one wall at a time in `REAL_hollow`, from far too weak to far too strong, and draw the share found. Then mark the true walls' own strength (`REAL_hollow` minus `SHELL_fair_hollow` at their depth) on the same axis.
- At the subtraction floor: missing, or too weak for this subtraction to show. On the rising part: buried. On the flat top and still not found: thrown away.
- Run west (70 % heard) and east (4 %) first. Chance level of the heard count is 7 %, from walls moved to wrong depths, so east is at chance.
- Also sort the plants by the number of loud false peaks within 1 m, to see whether Kepler's surprise holds for us.

**2. D with A: is east silent or covered?** Information about position grows with the power of the wall's own echo. Compare the power of `REAL_hollow` minus `SHELL_fair_hollow` at true inner wall depths, west against east.
- Equal power on both sides means east is buried. Much weaker on east means missing.
- Trap: our tracer does not repeat exactly between runs, and these files were saved at different times. Take the leftover at depths with no wall as the floor.

**3. B with the shell scans: the sign rule for walls.** Count the metres of wall that stay heard with all three outside models: `fair_hollow`, `fair_slab` and `errors_slab` (the last exists for west and east only). Do the same with the walls moved 2.5 m.
- What survives is proven. The difference to the 57 % (any side, perfect outside) is the price of not knowing the outer wall.

**4. B with the mirrored yard: a wall no single side can ever prove.** The garden wall foot appears inside at the same depth as its distance in front. A real wall at that depth fits the same scan. Plant one exactly there and one 1 m deeper, at equal strength, and compare the share found and the depth error.
- The opposite side should settle it, but on G502 east hears 4 %. "East does not see it" is then no evidence against a wall.

**5. E with C and G: our step may throw away direction.** C and G both step 5 cm. Our walk steps 10 cm. For one antenna that sends and receives, echoes from two directions look the same at 3.2 GHz when their sines differ by 0.47, for example straight ahead and 28 degrees to the side (calculated). Quarter wavelength there is 2.3 cm.
- Direction could separate a wall straight ahead from a garden or neighbour echo coming in at a slant.
- Check: the east raw tones have midpoints about every 5 cm. Focus them once as they are and once with every second midpoint, and compare the false peaks at true wall depths.

## Best cheap test

Link 1, on the laptop, with no new scan. Three rules to fix before the run:
- **Shape of the plant:** use the inner wall's own echo shape, from `REAL_hollow` minus `SHELL_fair_hollow` on the west side. The outer wall's shape is what our filter looks for, so planting that would flatter us.
- **Controls:** the same count with nothing planted, and with the answer moved 2.5 m.
- **Both steps:** plant once in the depth profile and once in the final level. The gap between the two curves is what our own steps lose. Loss before the depth profile can be tested on the east tones only.

I have not run it and have not timed it.

## Not read
- Le, Dogaru, Nguyen, Ressler 2009, "Ultrawideband (UWB) radar imaging of building interior: measurements and predictions", IEEE TGRS 47(5). Measured on a real barrack. Most likely place for a real inner wall level. No open copy found.
- de Wit and van Rossum 2016, "Extraction of building features from stand-off measured through-wall radar data", IEEE JSTARS 9, doi 10.1109/JSTARS.2015.2429737. Measured from a distance. No open copy found.
- ARL reports ADA522101 and ADA546373: the archive copies failed.
- NATO paper MP-SET-241-10-4: the site returned a web page in place of the PDF.
- Bucci and Franceschetti 1989, Bucci and Isernia 1997: known here only through source E.
- Deal and Nolet 1996 and Lévêque and others 1993: known here only through source B.
- Lagunas and others 2013 (inner walls by sparse search), and the NIJ sensor test report 245944: not opened.
