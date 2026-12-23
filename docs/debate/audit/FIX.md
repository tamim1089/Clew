# After the audit: how to fix your rows

Your list: `docs/debate/audit/fix/YOURNAME.txt`, one line per row: ID, verdict, what the auditor found and did. Fix each row in your `items.md`:

- WRONG: redo the sum or open the source yourself. If the auditor is right, correct the row. If not, write your number and the command that gives it.
- TOO STRONG: cut the text down to what the numbers show, or make the missing calculation. If the evidence is from 1 m only and the answer depends on distance, the state is `test`, and the row names the measurement that would settle it.
- NOT ANSWERED: answer the problem as asked, or set it to `test`, `hardware` or `hex`.
- CAN'T TELL: name a source that exists and holds the claim, or set it to `test`.

The named source must contain what the row says. If one of your scripts or files has the same mistake, correct it there too. No new claims beyond the fix. An honest `test` is better than a stretched `solved`.
Don't ask another helper for a second look: fresh auditors check every changed row, and they see only problem, answer and source. When done: `python3 docs/debate/agents/validate.py Yourname`, then report in 3 lines: how many corrected and still solved, how many set to test, hardware or hex, and any row where you think the auditor is wrong.
Limits as always: one core through `/home/hex/ai-bridge/slot.sh`, no commits, no pushes. Don't run `raven_far_p2.py`, `raven_far_p3.py` or `docs/debate/agents/raven/make_items.py`: they write old rows over `raven/items.md`.

## Last round (fix/YOURNAME_2.txt)

A fresh auditor looked at your changed rows and these did not pass. This is the last round, so decide each row for good:
- a wrong number, name or height: redo it, write the right one, keep `solved` or `ruled out`;
- the evidence is from 1 to 6 m and nothing was computed for 20 m, or the thing asked was not simulated: set `test` and name the measurement or run. Do not stretch it;
- the answer covers only part of the question: narrow the claim to what was shown, or set `test`.
Read your whole row again as a stranger would before you save it.

## Very last round (fix/YOURNAME_3.txt), 23 December, finish by 05:15

Most of these say "right numbers, but only from 1 m". For each: if the row can be answered for the 20 m stand from evidence we have, write that. If not, set `test`, keep the 1 m number with "from 1.0 m" beside it, and name the 20 m run that would settle it. "Nothing built" or "not measured yet" is `test` or `hardware`, never `solved`. Rows about a rule or a habit of ours count as solved only if the answer says what stops the fault from now on and that exists in a file.
