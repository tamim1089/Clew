# Audit of ticked answers: how often is a tick wrong?

Clew is a simulated radar that maps a villa from 20 m outside its garden wall (two men or two drones). A list of 2,330 problems has answers; a tick means "answered, and a second helper agreed". Tonight 7 of 13 ticked rows changed when their numbers were computed again, so we measure the error rate on rows drawn at random.

For each row on your sheet:
1. Open the source it names (paths are under /home/hex/Clew). Rerun the script if it takes under 60 seconds, or do the sum yourself. Do not read any `check.md`: those hold earlier verdicts and would steer you.
2. Give one verdict:
   - RIGHT: the source or your own sum gives the numbers written, and the answer settles the problem as asked for the 20 m stand.
   - WRONG: a number or a fact differs from the source or your sum. Write both values.
   - TOO STRONG: the numbers hold, but the text claims more than they show, or the evidence is from 1 m only.
   - NOT ANSWERED: true, but the problem as asked is still open.
   - CAN'T TELL: the source is missing or can't be opened. Say what you tried.
3. Write what you did in a few words. "Looks fine" is no check.

Be ready to say WRONG and equally ready to say RIGHT; the count is what matters, so don't lean either way. "Ruled out" is a fair answer when the reason holds.

Output file: `docs/debate/audit/result_X.txt` (X = your letter), one line per row: `ID | VERDICT | what you did | the fix, if any`. Change nothing else. No commits, no pushes, no installs, no web posts, no helpers of your own.
Laptop limits: one core, through `/home/hex/ai-bridge/slot.sh COMMAND` (it waits for a free core, stops a run after 90 s). Python with numpy: `/home/hex/Clew/.venv/bin/python`. Never open files or drawings of the villas G401 to G440.
