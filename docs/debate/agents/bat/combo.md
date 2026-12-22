# Call and listen (rescue case)

Join three things: the call-then-silence drill of rescue teams (from memory, not opened), time-locked averaging as in brain-wave tests (from memory), and our change-between-looks detector.

The officer calls on a loudspeaker at a logged second, then waits 5 s. Six times in two minutes. We average only the change that follows the call.

What each gives: the call makes a still person move; the clock removes fans and curtains, which do not answer; the radar says where the answer came from.

Expected (calculated, point echo, `sim/lab/bat_call.py`): one 2 cm movement in 5 s is as strong as 120 s of quiet breathing (-0.4 dB). Six such answers give +7 dB. A 1 cm answer gives +3 dB, 0.5 cm gives -3 dB. Even +3 dB takes sitting people from 0.61 to 0.72 at 1 m with 8 receivers (calculated, `sim/lab/bat_states.py`). It is added to the breathing look, never replaces it.

Kills it: a covert entry (no calling); a hiding or unconscious person who does not move; a cat that also reacts (height must reject it); copies of the person, which answer too.

Cheapest test: one simulated run, three sitting people, a 2 cm lean 1 s after each of six marks, same threshold, plus an empty house with a swinging curtain. Dead if sitting gains under 0.1.

Question for hex: may Clew assume a loud call is allowed (fire, collapse), or is every use silent?
