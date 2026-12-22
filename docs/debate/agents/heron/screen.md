# Room states: quiet, not searched, unhearable (a proposal, not built, not tried on an officer)

## The three sentences

1. Listened, nothing found: **"Room 3: no person picked up. Someone sitting or lying still can be here."**
2. Not searched: **"Room 6: not searched. We know nothing about who is inside."**
3. Radar can't hear it: **"Room 4: the radar can't hear in here. Check it as if someone is inside."**

The top line counts all three before anything else is read, for example:
"2 people found. 3 rooms quiet, 2 can't be heard, upstairs not searched."

Why sentence 1 says so much: at a 50-50 start, a silent room still holds a sitting person 47 % of the time and a lying one 49 % (calculated from simulated find rates, `sim/lab/heron_screen.py`). A room is never called empty or clear.

## How they look different without colour

| State | Fill, black ink on paper | Word printed in the room |
|---|---|---|
| Listened, nothing found | sparse dots | "3 quiet" |
| Not searched | diagonal lines | "6 not searched" |
| Can't hear | crossed lines and a dashed thick edge | "4 can't hear" |

- Plain empty floor is never used for a room. A room with no state gets "not searched".
- No green and no tick anywhere.
- The word does the work and the pattern backs it up, so a grey printout, a washed out screen or colour blind eyes still tell them apart (WCAG 1.4.1: colour is never the only cue).
- Pattern lines need 3 to 1 against the paper (WCAG 1.4.11). Today's hatch is 1.48 to 1.
- People stay a solid disc with a word, unlike all three patterns.

## Pass test (not run)

Show the screen in grey for 10 s. Ask for each of the three rooms: "Could someone be in there?" Pass only if the officer says yes all three times and can say which room was never searched. One "it's empty" fails the wording.

## Not solved

- Nothing today works out which room the radar "can't hear". A first attempt (`deaf_map.md`) does not carry from one villa to another. Until one does, state 3 can't be shown, and such a room would wrongly read "quiet".
- "Quiet" needs a real listening record per room. The page has none.

## Faults in app/villa.html (read only, nothing changed; screenshots 20:23, villa G41, legacy data)

1. Upstairs was never searched for people and the top line does not say so.
2. Unsearched hatching is nearly invisible (1.48 to 1).
3. At 390 px the "Top" button is off the screen.
4. Everyone is drawn standing.
5. Named boxes are drawn as beds and sofas with pillows and cushions nobody measured.
6. "Wall sure" and "Shut door sure" have no measured rate behind them.
7. Real and Both buttons show the true answer on the officer's view.
8. Footer holds scores and method words ("Sionna RT 2.2.1").
9. No time of scan, north mark, "you are here", night view or print view.

unslop-ui verdict for this page: heavy, in the footer and key above all. The `taste` skill studies a live public site through a browser tool this session does not have, so it was loaded and not run.
