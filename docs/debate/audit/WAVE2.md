# Open "test" rows that need no new scan (23 December, 13:56)
Go through your own rows with status test in docs/debate/agents/<yourname>/items.md. Pick up to 20 that can really be answered today by one of these:
- a sum (state the assumptions),
- a source you open and quote,
- stored scans of the houses already seen (G501 to G505), one light job of under 80 seconds,
- a fact in our own files or code, or a decision the owner already made (docs/debate/mass/BRIEF.md).
Take the easy, sure ones first. Skip a row if the honest answer still needs a scan, a part or a person.
For each, one line in docs/debate/audit/wave_<yourname>.txt:  ID | status | answer | source
- status solved or ruled out only if the question itself is answered. A method that was tried and failed is "ruled out" with its numbers. "Works near" does not answer a question about 20 m; say near range or 20 m.
- answer: at most 350 characters, plain words, every number with its unit and (simulated), (calculated), (measured by others) or (from others). Name seen or unseen house. Say less rather than more.
- source: the file that really holds the number (open it and look), or a full link you opened. If you made a sum, put it in sim/lab/<yourname>_wave2.py, let it print the numbers, and name that script.
The usual faults of today, avoid them: a source that doesn't hold the number; "government", "always", "every" where the source says less; a missing assumption (garden wall in the way, outer wall loss); the old count instead of the strict one (docs/debate/agents/otter/recount.md); closing a question as "not used" when it was never answered.
No people numbers for 20 m. Don't open houses G401 to G440 or G901 to G903 (results/oneside/r901_unseen.txt may be read). Don't change items.md, the page data, app/live.html or git. Laptop: 1 core each, through /home/hex/ai-bridge/slot.sh for anything over 5 seconds.
Finish within 12 minutes. Report: how many of each status and one META line.
Faults the checkers found in the first answers, 13:59: one old rule or one side only, written as if the radar as a whole had failed; counts on fewer than about 5 hits called "ruled out"; a label (shut doorways) that the script's selection does not match; half of the question left out. If one try failed and others were not tried, the status is test.
