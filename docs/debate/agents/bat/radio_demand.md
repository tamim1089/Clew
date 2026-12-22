# What the depth ruler asks of the people radio (for Seal and Lynx)

Simulated on the traced G502 front far file, sway pretended (sim/lab/bat_sweep.py, sweep.out, pole.out).

## Width (5 mm sway, leak 19 dB stronger than in the file, front wall ruler, error in mm: middle place / places over 0.5 mm)
80 MHz 2.45 / 100 %. 160 MHz 1.25 / 95 %. 240 MHz 0.25 / 10 %. 320 MHz 0.06 / 6 %. 400 MHz 0.05 / 5 %.
Three or four 56 MHz pieces spread apart with gaps fail (about 5 mm). So: one unbroken band of at least 320 MHz, 7 pieces of about 50 MHz.
25 mW without a permit lives in 2.40 to 2.4835 GHz. A 320 MHz ruler does not fit there. Say so to hex.

## How often and how long
- Sway of 2 mm at 1 Hz read 10 times a second and drawn straight between readings: about 0.1 mm off (calculated). So at least 10 ruler sweeps a second.
- One piece: retune, settle, listen 1 ms. Retune figures I found, none confirmed by a maker for these boards: bladeRF 2.0 about 0.24 ms (third-party fork, https://github.com/YSLin901019/bladeRF2_sweep_ext-0.16.0-S.2, seen only as a search summary); about 2.4 ms within one gain range and over 100 ms across the 1.3 or 4.0 GHz borders (pull requests to https://github.com/analogdevicesinc/no-OS, search summary). B210: no figure found.
- 7 pieces: 9 to 25 ms a sweep (calculated). That fits 10 a second if the ruler stays between 1.3 and 4.0 GHz. A sweep across 4.0 GHz may not.
- During 25 ms a 2 mm, 1 Hz sway moves up to 0.3 mm. Stamp each piece with its time, or sweep up then down.
- Each retune is assumed to give a random phase. Every piece then needs its own zero: the direct leak or a cable loop. Not tested.

## Tripod or pole, sideways
Path change there and back per mm of sideways sway: 0.17 mm at 5 degrees off straight, 0.52 at 15, 1.00 at 30.
Made-up data, 25 mW, depth ruler only, person within 10 degrees of straight, still things 20 dB over him at up to 35 degrees; same sway both ways:
0.5 mm rms found 100 %; 1 mm 75 to 78 %; 2 mm 15 to 22 %; 5 mm 15 %. With both directions measured: 100 % at all four.
So the depth ruler alone rescues a mount that sways under about 0.5 to 1 mm sideways. A pole leaning 5 mm with the gusts is not rescued.

## Settling test
Bench: B210 or bladeRF, one wall 20 m off, hop 7 pieces, log retune time and phase zero, move the antenna 5 mm on a ruler. Dead if a sweep takes over 100 ms or the read-back is off by over 0.5 mm.
