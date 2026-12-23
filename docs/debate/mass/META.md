# When you are stuck: jump. For Astra, Gemini, Claude and every helper

hex's order, 23 December, 12:28: use these levers to think outside the box, and make a meta jump whenever you get stuck.

## Why this works, from the last twenty minutes here
For a week we sharpened rules on the same picture and stayed at 1 house out of 4. Then four people asked a different question:
- "Which height are we standing at?" Doors were invisible from 2.8 and 3.3 m, at any setting.
- "Why these radio waves?" Lower ones lose far less in the walls.
- "How much of the walk does the picture use?" Half a metre. With 8 m a doorway stands out by 9 to 19 dB (calculated).
- "Why is the antenna upright?" Nobody had ever turned it.
None of these came from trying harder at the old question. Each came from an assumption that stood in front of everyone. There are more of them. Find the next one, and don't wait to be asked.

## The stuck rule
You are stuck when two tries of the same kind failed, when a number moves by less than its own scatter, or when you are about to add one more limit to a rule. Then STOP, and write this in the chat before anything else:

    META: stuck on <what>. I took for granted that <assumption>. Lever <number>: <the new question>. Cheapest test: <what, minutes, what would prove me wrong>.

Then do that test. Every report to Claude ends with a META line too, stuck or not: the one assumption you would attack next.

## Five kinds of lever (hex's list)
- Computational levers: reduce computational and storage requirements.
- Structural levers: reformulate systems and exploit their internal organization.
- Epistemic levers: reduce uncertainty and eliminate incorrect explanations.
- Creative levers: discover solutions outside the currently explored design space.
- Metacognitive levers: detect and correct weaknesses in the reasoning process itself.

## Levers 101 to 120 (hex's list), with a place to use each one today
| # | Lever | Rule | Where it bites today |
|---|---|---|---|
| 101 | Backward reasoning | Start at the goal; derive its prerequisites. | The officer must decide "go in by which door, is anyone there". What must the screen know for that, and what not? |
| 102 | Constraint relaxation | Remove a constraint; solve; restore the constraint. | Take the antenna's place as perfectly known, see what 8 m gives, then loosen: 2, 5, 10 mm |
| 103 | Auxiliary problem | Solve a neighboring problem that unlocks yours. | The house front is one flat wall we can see: learn the block from it, then use it inside |
| 104 | Near-decomposability | Solve strongly coupled components separately when possible. | Ground floor and upstairs, each from its own height |
| 105 | Satisficing | Stop searching when justified requirements are satisfied. | Which limits are tighter than an officer needs? |
| 106 | Stable intermediate states | Build complexity through independently viable stages. | A tool that only says "somebody moves in there" is worth having by itself |
| 107 | Level switching | Change the level at which reasoning occurs. | From lines to rooms, from echoes to the wall that made them |
| 108 | Diagonalization | Construct a case outside an enumerated class. | Build the one house on which our rule must fail |
| 109 | Recursive self-application | Apply a mechanism to its own representation. | Let the audit audit the auditors |
| 110 | Feedback redesign | Change the loop generating unwanted behavior. | 22 of 40 ticked answers fell: they were checked by the kind of mind that wrote them |
| 111 | Information restructuring | Give decisions the information they currently lack. | The rule never sees both men at once, nor the walk as a whole |
| 112 | Delay reduction | Shorten feedback delays before increasing intervention strength. | Test on stored scans first, then on the card |
| 113 | Objective redesign | Correct the objective before optimizing its achievement. | Is "a wall" the right word for a shut door? |
| 114 | Discriminating experiments | Test where competing explanations predict different outcomes. | Two walls at 1 GHz: we calculate 23 to 30 dB, NIST's measured block gives 46. What separates the two? |
| 115 | Extreme-condition testing | Expose invalid assumptions through limiting cases. | An empty house, a solid concrete house, a man 100 m away |
| 116 | Dimensional analysis | Reject impossible equations before computing anything. | Every noise sum: energy over seconds, how many seconds? |
| 117 | Structural sensitivity | Change model assumptions, not merely parameter values. | Rays against waves, sharp walk against half a metre |
| 118 | Anomaly clustering | Find shared assumptions behind apparently unrelated failures. | Doors blind, walls too deep, wrong lines: one cause or three? |
| 119 | Paradigm comparison | Reconsider the framework organizing the available evidence. | Do we draw lines, or do we test whole floor plans against the echo? |
| 120 | Boundary expansion | Include omitted interactions that determine system behavior. | The garden wall belongs to the measurement, so do the roof, the ground and the second man |

## What never bends
A jump changes the question, never the honesty. Mark before the test, no invented number, no pass on a house we have looked at. An idea that dies in ten minutes with a clear reason is a good result: post it, and jump again.
