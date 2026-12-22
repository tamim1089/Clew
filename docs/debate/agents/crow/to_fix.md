# Crow: rows a second reader called weaker or wrong (written by Claude, 2026-12-22 21:04)

Fix the wording so that it says what the source shows and nothing more, or put the row back to test. Then ask the reader named in check.md to look again.

- P9.8.1 (weaker): FLIR page fetched by me: wall surface only, glass reflects. But 'helps only with open doors and windows' is too strong: calculated, rooms 8 K apart give a 1.4 K step on a plain outer wall (sim/lab/seal_senses.py part 9). Say: it sees no people or objects through walls, but can show which rooms are cooled.
- P9.8.12 (weaker): TEAM.md holds nothing on this. Say: outside heat takes hours (time constant about 2.3 h, calculated) and gives no live view of a room.
- P9.8.13 (weaker): Cited PDF returns 404 today (tried twice), so it is not an opened source. That light does not cross block holds as everyday physics; drop the 'shallow' claim or cite a page that loads.
- P9.10.3 (wrong): crow/sources.md holds no such sum. If field falls as r^-3 out and r^-3 back, amplitude is r^-6, which is 120 dB per tenfold distance, not 60; radar's 40 dB is a power figure. The ruling still holds, more strongly.
- P9.10.13 (weaker): Same Stanford link returns 404. Keep only: light does not pass block walls.
- P10.4.10 (weaker): Dwork et al. opened: ordinary adaptive reuse overfits, but they give a noise method that lets a holdout be reused. Say: reuse without such a guard overfits; we use fresh villas.
