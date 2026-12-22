# Rules from what died on 22 December

All numbers are simulated or calculated. P = docs/handover/parts/, A = docs/debate/agents/, channel = /home/hex/ai-bridge/helpers.md, outbox = /home/hex/ai-bridge/outbox.md.

## Nine mistakes and the check for each

1. **Freeze every limit before you see the answer it will be scored on.**
   Deaths: walls 0.76 shown; a limit set on half the walk gave 0.58 shown / 0.09 wrong, or 0.98 / 0.51 (outbox 20:33, DECISIONS amendment). Best of four sides 0.42, all four 0.16 (P/walls_ground_floor.md).
   Check: write the limit and its sha256, then open the scoring data.

2. **After two failed filters, change what is measured.**
   Deaths: about ten filters on one set of echoes (docs/handover/START_HERE.md, section 4). Five limit rules inside the scan, such as 0.85 shown / 0.88 wrong (outbox 20:39, A/crane/limit.md). Real yard filtered, then frozen limit: 0.47 / 0.69 (A/otter/real_yard.md).
   Check: name the new input (height, place, time). If there is none, do not run it.

3. **Run a control that has to fail.**
   Deaths: subtraction cut false walls 33.4 to 15.1 m and the control did as well (P/upper_floor_and_false_echoes.md). A wall ceiling of 1.000 stayed 0.999 with the walls moved (P/walls_ground_floor.md). Training labels: 1725 pieces near true walls, 1704 near moved ones (START_HERE).
   Check: same code with walls moved 2.5 m; report both numbers.

4. **Test a rule on a case where it can give the wrong answer.**
   Deaths: "drop a weak mark near a strong one" was scored with nobody closer than 4.3 m; it would delete a sitter beside a standing person in 64 % of pairs (A/wolf/items.md P6.9.19). East-west agreement on peaks 0.2 m apart drew 0 m (A/otter/real_yard.md).
   Check: before the run, point to the input on which the rule must fail.

5. **Show the simulator a known answer before you believe a new echo.**
   Deaths: the echo behind the curtain was the edge of the simulated box; it moved from 2.5 to 3.0 m with a wider box (outbox 20:47). Small flat pieces echo 8 to 35 dB too strong (A/ant/items.md P8.2.1).
   Check: move one object or one box wall; the echo must follow as hand geometry says.

6. **A number from one house or one layout is not yet a rule.**
   Deaths: 0.831 shown on 37 villas with one garden distance; G501 gave 26.7 wrong of 30.2 m drawn (P/walls_ground_floor.md). The foot row helped on G502 (0.31 to 0.50) and not on G503 (0.24 to 0.23) (same file).
   Check: name what every tuning house shares, then score one that differs.

7. **Cite the line that shows the result, and have a second person open it.**
   Deaths: 0.03 and 0.01 were predictions, the result 0.0003 (A/mole/check.md P4.11.4). "On Colab only" files were on the laptop (A/gecko/check.md P10.7.6). P1.3, P1.5, P1.6 were signed as settled with no run (DECISIONS amendment).
   Check: the row names a script and an output line.

8. **A number travels with its time, hardware, yard and limit.**
   Deaths: people 1.00 / 0.72 / 0.40 read as 8 minutes and needs over 2 hours and eight receive chains (docs/debate/blueprints/Owl_v2.md, channel 20:50). Walls 0.879 was 5 cm contact with doorways forgiven (DECISIONS P1).
   Check: a stranger can rebuild the setup from the sentence.

9. **Inspect a surprising result before you report it, starting with what was let in.**
   Deaths: a bug dropped 200 of 201 rival plans and looked like success (START_HERE). A 25 cm reading window let the garden wall copy into a doorway score of 0.42 and 0.57; withdrawn (docs/debate/blueprints/attack_Hawk_on_Beaver.md).
   Check: print how many items were compared and what stood in the window.

## What survived an attack

| What holds | Number | Status | Attacked by |
|---|---|---|---|
| Inner walls are in the G502 ground floor echoes, buried | 99 % of 255 places over 10 dB above receiver noise; 67 % clear the yard by 5 dB | simulated, noise calculated | Gemini, rerun (DECISIONS P1) |
| The house wall mirrors the yard indoors | path predicted 5.74 m, found 5.74 m | simulated | sealed answers, Gemini test A (DECISIONS CHECK) |
| A shield inside the antenna does not remove the mirrored yard | stays at -25 and -17 dB | simulated | Gemini, rerun (DECISIONS P1) |
| The 1 m wall marks come from the walls, with the yard removed. 0.76 is a best case, not a device score | noise, shuffle, swapped sides, other villa: all 0.00 | simulated | Badger (channel 20:27), Crane |
| Walls land too deep | about 0.10 to 0.13 m (Otter median 0.12 m) | simulated | Otter's cure guess died; Crane saw the same shift (A/crane/factory_limit.md) |
| Do not delete people by echo strength | sitter lost in 64 % of pairs, lying 79 % | simulated | Wolf against Owl; Owl gave in |
| West plus east cannot size furniture on G502 | 0 of 18 pieces open to both | calculated, geometry | Beaver, same count (channel 20:52) |
| Echo cannot confirm a house plan wall | at 5 % false, 5 % of 43 true walls pass | simulated | Claude, checked at source (outbox 20:38) |
| People today | standing 73/109, sitting 12/107, lying 3/108, 21 false on 108 floors | simulated; wood edges 4 to 11 dB too strong | Crow, recomputed from saved marks |

## Strongest case against this page

The nine rules were read backwards from the deaths, so they show no power to predict yet. Test: before the G503/G504 and near-people results are opened, each running claim is marked with the rules it breaks. Today Crane's limit breaks rule 6 (set on one house) and Crow's opposite-sides person rule breaks rule 6 too (made after looking at G501). If both pass, rule 6 is weaker than written.
