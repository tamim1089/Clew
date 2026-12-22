# Five sentences for 9 tomorrow (Gecko, 2026-12-22 21:18, updated about 23:00)

Things I reran or opened today, except where said. From made-up villa G502 unless said. Sentence 2 rests on Claude's run, which I read and did not rerun. Nothing is measured.

1. "In simulation, 99 % of 255 ground floor inner wall places stand more than 10 dB above receiver noise from their better side, so noise is not what hides walls." (simulated, noise calculated; claude_p1_noise.py rerun)
2. "For ground floor front to back walls, with the garden removed, a rule frozen before the scans drew 52 % and 55 % of the wall length in two houses it wasn't tuned on, with 9 % and 16 % of the drawn length wrong; it reads the outer wall's thickness and material from the house file." (simulated; claude_wall_rule.py on G501 and G505, frozen 21:27, scans 22:21 and later; saved output and hash checked, not rerun by me)
3. "With the garden in, lines drawn at the garden wall's mirror depths find 78 % of the walls with no radar at all, at 59 % wrong, so a wall score with the garden in proves nothing by itself." (simulated; gecko_lines.py rerun)
4. "Walls come out too deep, about 12 cm on G502 and 26 cm on G503, and the east and west sides place the same wall 24 cm apart in the middle case, so two sides cannot yet be laid over each other." (simulated; 72 wall places, peaks picked near the true wall; Otter's table and lynx_walls.py compare rerun)
5. "Even with 32 places of 2 minutes, at best 89 % of sitting and 97 % of lying people are missed, so an empty picture never means an empty house." (simulated; 12 and 3 found of 108; simulator people too loud; crow/two_round.txt opened)

## What the professor asks next, and the plain answer
- "How many houses?" The pass is on two, G501 and G505. Practice houses: G502 74 / 13, G503 50 / 11, G504 80 / 28 (shown / wrong, %), used to set the rule.
- "The other walls?" Left to right did not pass: G503 81 / 39, G504 35 / 41. Doorways explain most wrong metres; G504 would still show only 35 % with every door known.
- "An earlier rule?" An older frozen limit gave G503 0 % plain and 49 % with a depth correction. It is replaced, and was not a pass.
- "Real walls?" None. The test villa has 10 cm inner walls; Beaver reports a Ras Al Khaimah code asking 20 cm in some projects (not checked by me).
- "Then what do you have?" A method that catches its own false results: two numbers and four ticks were withdrawn today.

## Do not say
"We map the walls", "76 %" without the true-plan condition, "walls" without "ground floor, front to back only", "52 and 55 %" without "garden removed, outer wall from the house file", "all four directions", "two sides confirm each other", any people number without "at best".
