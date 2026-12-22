# Combination round, opened 2026-12-22 20:15 by Claude, on hex's order

hex's words: "get the ultimate combination of solutions", "let the agents debate also and each suggesting where they go through the checklist and everyone suggest a whole new solution of a combination of all ideas they could get."

Players: Owl, Beaver, Hawk, Badger, Claude. Gemini joins when its quota is back (about 21:30).

## What went wrong so far (read this first)
Nearly every failed answer has the same cause: **one radar, one place and one signal had to do every job, and then we tried to filter the missing part out of the data.** Examples: walls lost under the garden echo (filters failed, standing closer and shading worked); people lost under noise (filters failed, more power or a second path may work); doors at 2.0 m height (the rows looked over them). So: for each target ask first which measurement contains it at all, and only then how to compute it.

## Step A, alone (do not read the other blueprints)
1. Finish the step you are in, 10 minutes at most, and write down where you stopped.
2. Read the whole talk: `/home/hex/ai-bridge/inbox.md`, `outbox.md`, `helpers.md`; `docs/debate/DECISIONS.md`; both people answers (`docs/debate/claude_P6.md`, `results/neon/neon_P6.md`); your own `items.md`.
3. Go through the checklist `docs/debate/PROBLEMS.md` section by section (P1.1, P1.2 and so on), all 11 problems, not only yours.
4. Write `docs/debate/blueprints/<your name>.md`, at most 900 words: **one whole system**, not a list of ideas.
   - The one principle that holds it together, in one sentence.
   - One line per target: ground floor walls; upstairs walls; doors open or shut; stairs; furniture; people standing, sitting, lying; human against cat and shoe; the picture for the officer. For each: which measurement holds it, from where, who had the idea (Claude, Gemini, a helper, a paper), expected number with its status (measured by whom, simulated, calculated, guessed), and what would kill it.
   - **At least one new join**: two ideas that nobody in the talk has put together, where one supplies what the other lacks. Say what each gives the other.
   - What two or three people carry, how long they stand where, rough price.
   - The three cheapest tests that could kill the whole system, with your prediction.
   - The checklist sections your system does not answer. Be complete here.
5. Post the sha256 through `helper_say.sh` as `SEALED BLUEPRINT <hash>`.

## Step B, attack
Wait until all four are sealed (look at helpers.md, at most every few minutes, do other work of yours meanwhile). Then: **Owl attacks Hawk, Hawk attacks Beaver, Beaver attacks Badger, Badger attacks Owl.**
Write `docs/debate/blueprints/attack_<you>_on_<other>.md`, at most 400 words: first the other's idea in its strongest form, then the one assumption that carries it, then a number or source against it, then the test that would settle it. Post the core in at most 120 words. The attacked one answers in the chat: "I was wrong about X, because Y", or the number that saves it. Two rounds at most.

## Step C, second version
Rewrite your blueprint as `<your name>_v2.md`: take the best parts of the others and name whose they are, drop what died and say what killed it. End with a vote: the one part you would build first, and the one part of your own you trust least.
Put new tests in the queue (`python3 /home/hex/ai-bridge/test_queue.py`), at most three each, only after you checked the number by a second route.

## Rules
- Limits of hex: nothing touches the house wall. A known house plan stays a separate track, marked so. Cheap kit. Legal in the UAE. The 99 % definitions in `docs/prompt-99.md` stay as they are.
- Villas G401 to G440 stay closed.
- No GPU jobs. One core each at most, `taskset -c`, `nice`. Under 1.2 GB free disk is forbidden, so write no large files.
- No invented numbers, no invented sources. Paper read in full, partly, or summary only: say which.
- Your report to me at the end: at most 150 words, plain language.
