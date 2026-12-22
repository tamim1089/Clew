# People from 20 m outside the garden wall (Owl, written 2026-12-22)

All numbers are SIMULATED unless marked. Practice house G501, ground floor, 8 body spots 2 m from the front or back wall.
Paths traced by Wolf from 20 m outside the garden wall, garden wall kept. His trace is not converged (about 2 dB in the middle).

## The radio
- 2.400 to 2.4835 GHz, 13 tones, 25 mW e.i.r.p. Free without a licence for radiodetermination (TDRA UWB and short-range rules v5.0).
- Each unit: 4 send and 4 listen antennas in a row 1.4 m long, about 12 dBi each (computed from a 20 cm patch, no part chosen).
- On a tripod or a guyed 6 m mast. Bat: a light 6 m pole without guys sways about 45 mm (calculated).
- With a police permit (TDRA art. 3.3) one could ask for 2.5 W e.i.r.p. (100 times more). We have not applied, and I do not know if TDRA would grant it.
- The wall-radar rule ends about 1 m from the wall and bars aircraft. A drone needs its own flight approval.
- 1 microwatt: nothing is found.

## Found and false
"Right place" = the strongest mark is within 2.5 m of the person (a mark put down by chance does so 12 times in 100).
"False" = other marks more than 2.5 m from the person, per person in the house. Two units on neighbouring sides.

TABLE

## The sum, redone
The first sum (`sim/lab/claude_far_sums.py`) gives 63 dB over noise for 25 mW and 120 s.
- It charges -5 dB for breathing. A 3 mm breath at a 12 cm wave moves -19 dB of the echo (5 mm: -15 dB). Calculated.
- It takes a 0.3 m2 body. The team's traced bodies are -11 dBsm, 6 dB less.
- Its person line has no garden wall. From 2.8 m the look goes through it.
- Traced, sitting person, best of 12 places, 120 s, 25 mW, 8 dBi: median 5 dB from 2.8 m, 20 dB from 6 m. About 15 dB is needed.

## Where the false marks come from
A single point in empty space, as strong as the traced person, makes almost as many false marks as the house does.
So most false marks are sidelobes of the radio itself, not other paths: the traced row has antenna pairs 20 cm apart (1.6
wavelengths) and its 13 tones are weighted flat. A row with listen antennas 12 cm apart and send antennas 48 cm apart, with
tapered tones, cuts them most. Either change alone does less. Two units, 8 minutes, 12 dBi,
free space only, right place / false (`sim/lab/people_owl_farrow.py`):

ROWTABLE

In the house the other paths add up to about 1 mark per person on top. From 6 m they also put the strongest mark in the wrong
place: standing is right 0.62 to 0.75 of the time in the house and 1.00 in free space. From 2.8 m they do not. Not yet fixed.
The new row is wider apart, so each listen antenna is about 11 cm wide: 10 dBi rather than 12 (calculated, no part chosen).

## Three rules, and what would break each
1. At the free power, noise decides for sitting and lying people. Lying is at chance from both heights (right place 0 to
   0.12, at 8 or 16 minutes). Sitting is right 0.04 to 0.51 of
   the time at 8 or 16 minutes, more from 6 m. Breaks if lying is found above 0.5 at 25 mW.
2. At high signal, the antenna row decides the false marks. Removing each found point's own picture helps only a part
   (grid of 0.6 m). Breaks if the new row in a new trace still shows more than 4 false marks per person at 2.5 W.
   Noise is not the cause: 0 marks in 3017 noise-only maps.
3. The house's own still echo drops out, because only moving energy is kept. This holds only if the unit does not move.

## The one card run that would prove me wrong
Trace G501 from 20 m with 32 million rays, with ANT, TX and RX in `sim/lab/wolf_people_far.py` set to the NEW positions
(send -72, -24, 24, 72 cm; listen -18, -6, 6, 18 cm from the middle), then on the laptop, tapered:
`python sim/lab/people_owl_farmap.py docs/debate/agents/people/geo <cache folder> <trace folder> 8 2 taper`
PREDICTION, frozen before that run: at 6 m, 2.5 W, 12 dBi, standing right place 0.6 to 0.9 and false 3 or fewer per person.
At 25 mW, 12 dBi, 6 m: standing right place 0.5 or more, lying under 0.3.
KILL: false above 4 per person at 2.5 W, or standing right place under 0.4 at 25 mW.

## Not known
- Where to stand: Badger shows that 20 m spots lie mostly in neighbours' plots (G501: only the west side is open).
  My two-unit numbers also use front, back and east, which a real team could not use at G501. The street gives 12 to 15 m.
- One house, one floor, 8 spots: a found share can be off by about 0.2.
- Not modelled: cars and people moving outside, neighbours' Wi-Fi, windows, shake, two or more people at once in the map.
- The radio itself: the house's still echo cancels in software, but square in front it is about 90 dB above a sitting
  person (65 to 72 dB from a corner or one end; Lynx, calculated). My numbers assume a receiver with that much range.
- A cat counts as a person here. Found at 8 minutes: 0.00 to 0.04 at free power, 0.13 to 0.26 at permit power (one-pixel test).
- Antenna row of 8 on a mast or drone: not designed. Fewer antennas: see the last table.
