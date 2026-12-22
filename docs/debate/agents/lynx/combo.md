# Lynx combo: the still echoes as the radio's own ruler (untested)

Join Claude's 25 mW radio, EPFL's second transmit output that cancels the leak, and radio astronomy's self calibration: use what is still to remove the instrument's faults.

- The second output buys isolation. Without it a 10.5 bit receiver at 25 dB isolation loses about 19 of the 44 dB (calculated).
- The leak and the wall echo are still. Fit them every frame and take them out with their changes. Common amplifier flicker goes (60 dB on a toy, partly by construction).
- Three still vectors (leak, wall, wall slope) also take out antenna sway, but only 26 dB with 20 reflectors at mixed angles (calculated, toy). At 0.1 mm sway the rest is 13 dB under the person. At 1 mm it would be 7 dB over.

Guess: +30 dB of real gain, so sitting people go from 0.08 toward 0.86 (Claude's noise only table, simulated). That is an upper figure.

Kills it: the canceller's own flicker (not common to the wall echo), or pole sway above 0.3 mm that the fit cannot remove.

Cheapest test, one evening: Two patches, a two output radio, a block wall, a metal plate on a slow motor. Record with the plate still and moving, pole touched and untouched. Pass if the leftover sits 80 dB under the wall echo at 0.15 to 0.6 Hz.
