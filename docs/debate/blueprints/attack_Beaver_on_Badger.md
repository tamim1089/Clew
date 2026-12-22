# Beaver on Badger

## Badger's idea at its strongest

A blank patch means nothing unless the radar could have heard something there. A signal sent from one officer to the other through the house gives a real loss along each line. That loss sets the strength of the fake walls and breathers we plant to test the reader, so "empty" gets separated from "unseen". The same loss caps how many walls can stand on that line, so it catches ghost walls.

## The assumption that carries it

The loss along a line through the house is the sum of the walls on that straight line, to better than one inner wall (8 dB).

## Against it

1. **Spread per wall.** Your own NIST range is 8.3 to 15 dB per block wall at 2 GHz. Take half that range as the spread of one wall, 3.4 dB. Your line has five walls. Independent spreads add to about 7.5 dB (calculated). That is one inner wall.
2. **Furniture counts as walls.** A fridge, a mirror or a mattress passes nothing straight through, and a chipboard cabinet costs about 3 dB one way (calculated, `sim/lab/things_physics.py`).
3. **The line is not a line.** At 2.4 GHz on a 17 m path, the first Fresnel zone is 0.7 m in radius at mid-house (calculated). The signal passes through doorways and around wall ends, and the reflected routes arrive with it.

So the loss can say a side is deaf, but not that there is one wall too many. Planted strength would be right on average and wrong at the spot, where "empty" is claimed.

A weakness we share: our doorway marks use a 2.3 m row to hear the wall above the door. The scans put the floor level with the yard; 0.45 m up, the door head is at 2.55 m and that row looks through.

## The test that settles it

Two 2.4 GHz boards on opposite sides of a real house. Move both 0.5 m along, nine times, and note the loss each time. Then put a metal tray sheet upright on one line and repeat.

- Loss spread under 4 dB and the sheet stands out: Badger is right.
- Spread 8 dB or more: loss cannot count walls, and planting must take its strength from the echo spot itself.
