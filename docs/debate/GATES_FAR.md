# Gates for the 20 m setup

Written 23:00:56 on 2026-12-22, before the first far scan file existed
(the card finished it at 23:01:41, it reached results/neon at 23:02:39). The path table check was added at 23:01:53,
before the file was on the laptop. Proposed by Badger.

hex's pass marks in docs/prompt-99.md stay as they are (99 %). These gates only say whether a part is worth building on
or dead. Nothing here may be called reached. All numbers are on simulated scans.

## Rules for every part
- Practice houses: G502, G503, G504. Unseen: G501, G505, R01, R02 (no far file of theirs may be opened before the rule
  is frozen). G501 and G505 walls were scored once from 1 m tonight, so a claim also needs R01 or R02. G401 to G440 stay
  closed.
- One script per part, its sha256 written here before the first unseen far file is opened. Each unseen house scored once.
- Each unseen house also gets one run with the distance to the house wiggled along the line (10 cm slow, 1 cm random)
  and read from the scan itself, and one with neighbours and car left in. Without both, a claim says "clean yard,
  straight line only".
- "Works" needs every unseen house. "Dead" is both unseen houses on the dead side. Anything between is "not yet".

## Lines
| part | works from 20 m | dead | control that must fail |
|---|---|---|---|
| Simulator, first | one window traced with seed 42 and 43, and with the path table at 2^27 and 2^28, differs by 15 dB less than the weakest echo used; outer wall echo straight ahead within 1 dB of the mirror formula; no window at the path cap | difference within 6 dB of that echo | none: if it fails, no other line below counts |
| Walls, ground floor | shown 0.50 or more and wrong 0.30 or less | shown under 0.25 or wrong over 0.60 | same rule with the inner walls taken out draws under 2 m; walls moved 1.0 and 2.5 m score under half |
| Walls, upstairs (antennas 4 to 6 m) | shown 0.40 or more and wrong 0.35 or less | shown under 0.15 | upper inner walls taken out: under 2 m drawn |
| Doorways | half or more of the doorways in shown walls found, open or shut right 8 in 10, at most 1 false door a house | on practice, a known doorway dips under 3 dB against the wall beside it | doorways walled up: found rate no higher than the false rate |
| Furniture | 40 % or more found within 0.3 m with the right type, at most 30 % of boxes false | under 15 % found or over 60 % false | furniture taken out: at most 1 box a house |
| Garden | half or more of the things in the garden placed within 0.5 m; no wall drawn inside the house at 1 or 2 garden depths | a garden wall's copy drawn inside the house | garden wall taken out: the copies vanish |
| People | each person found, none in 2 empty houses, with the poles swaying 2 cm and a drone 5 cm, both looks traced in one batch | what is left of the still house after motion repair is louder than the person | empty house with the same motion: no person; cat and shoe not called people |
| Hardware | each part with a price and link, its line in the link budget, and a bench test before buying that can prove it wrong; 10 dB or more spare for a breathing person behind both walls at legal power; the permit needed is named | less than 0 dB spare at legal power, or no legal way to send from 20 m | transmitter off: the receiver reads the noise the budget predicts |

Furniture and people in this tracer are flat boxes that only mirror (diffuse scatter off). A pass for them, or a fail,
says nothing about real things until the same case is run with scatter on.
