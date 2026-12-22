# Brief for the handover, 2026-12-22

The user's words, 16:1x: "STORE EVERYTHING AND GET FINALLY NOTES AND TRIAL AND ERROR PROCESS FULLY SO THAT WE MOVE TO ANOTHER ai".

So: no new experiment, no new trace, no new rule. Every part gets one file, `docs/handover/parts/<part>.md`, that an AI without any of our memory can work from. The reader has only this folder.

Before writing: stop your own waiting or running jobs on Colab, by process id, only yours. List which ones you stopped and what each would have answered. Copy your own scripts and results that exist only on Colab into the repo (`results/oneside/...`, `sim/lab/...`); raw scans stay there, name them.

Write from your log and the raw result files, never from memory. Every number has a status (measured, simulated, calculated, source), the villa or number of cases, and the file it stands in. A number you cannot find again is left out or marked "not found again".

Sections, in this order:
1. Goal and pass mark of this part, in the user's words where they exist.
2. Where it stands: best number that holds, how far from 99 %, what must not be quoted any more and why.
3. TRIAL AND ERROR, complete and in order of time. For each attempt: the idea, the prediction made before, the result, why it failed or held, the verdict (closed, open, in reserve), files. Failed ones and mistakes of ours count as much as good ones.
4. Traps: errors in the simulator, the code, the labels, the scoring that cost us time, and how to notice them.
5. Unfinished: what was running or waiting, what is needed to resume it, exact commands.
6. Not tried yet, best first, each with the reason and the cheapest test. Mark guesses as guesses.
7. Files: code, frozen files with their checksum file, results, logs.

Rules: plain English, short sentences, no dashes as punctuation, no praise. No passwords, no email addresses, no name of the villa owner. No commits, no deletions, nothing sent outside. As long as it must be to be complete.
