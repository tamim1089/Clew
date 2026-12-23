# Clew: the first real measurement

**Note of 23 December, 20:16.** This plan was written at 13:35 and never started. Since then G902 and G903 failed, so 1 of 3 unseen houses passed and the good news below no longer holds for the method as a whole. Step 1 is done. The rest still stands.

**Good news, 13:35.** G901, the first house kept back from the wall reader until today, passed: 65% of the walls shown, 27% of the drawn line wrong (simulated; random lines show 4%). The ground floor alone missed the mark (33% wrong, limit 30%). Doors: 0 of 4 found.

**The biggest open problem:** we have not checked the simulator against a real wall. Every wall result assumes its echo strengths are right. If they are wrong, more simulated houses won't show it.

## Three ways to get real evidence
1. **Our own wall (strongest).** Borrow an analyser from the professor. Put a movable wall panel behind a real block wall and see if we hear it come and go. This tests walls directly, but nobody transmits before the university says yes.
2. **Someone else's recordings.** TU Darmstadt recorded people behind a real hollow block wall and a wooden door: 62 recordings, 6.3 to 8 GHz, radar 21 cm from the door (source: their paper). Good for "is someone there". It can't test inner walls or 20 m.
3. **Your phone and this laptop.** Hotspot on one side of a house wall, laptop on the other. It gives our first real wall loss at 2.4 GHz, for free. It can only warn us about a hopeless wall.

## Steps
1. **Until 15:00, today's job carries on.** Score G902 and G903 with the same frozen rules, update the README, push, and give you the plain report. No new wall readers.
2. **After the scans, 20 minutes: the phone test.** Five spots on one outside wall; you hold the phone, I read the laptop. Not earlier, because joining the hotspot could cut the link to the card.
3. **Today: write the prediction for the professor's room.** Expected delay and strength of the panel's echo, saved before anyone measures.
4. **Today: update the message to the professor.** Add the movable panel and a helper who moves it without telling us. You send it.
5. **On the day, close up first.** Panel in 10 times and out 10 times, in random order. Then repeat from 20 m.
6. **Then the doorway:** solid, open and shut, 10 times each, as Astra planned.
7. **While we wait:** try "is someone there" on the Darmstadt recordings, on Colab. The file is 9.4 GB and the laptop has about 1 GB free.

## Test the wall before the door
Astra starts with the doorway. I disagree and would start with "is there a wall at all". In simulation we find walls in whole houses and we don't find doors (0 of 4 on G901). On one bare simulated wall an open and a shut door were 15 dB apart from an antenna at 1.2 m, and looked the same from 1.5 m, so a door test needs the right height. If it failed, we wouldn't know whether walls work.

## Pass or fail (my proposal, fixed before the day)
- **Pass:** panel found at least 8 of 10 times when it is there, at most 1 of 10 when it isn't, and its echo within 6 dB of the prediction.
- **Weaker than that:** put the measured loss into the simulator, rescore the three houses, and shorten the distance we claim.
- **Nothing heard from 20 m:** the 20 m wall map stops, and we walk closer until it works.
- The 40 final houses stay closed until this is known, because they can be used only once. They need about 23 hours on the T4 (calculated).

## Your three answers
- Is "wall first, then doorway" fine?
- Can you do the phone test today, and at which wall?
- Can you make a free IEEE account for the recordings? Their page doesn't make clear if free is enough, so don't pay.
