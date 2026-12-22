# The radio for 20 m outside the garden wall (lynx, version 2, 23:05)

Calculated (sim/lab/lynx_far_radio.py) unless a link says otherwise. Nothing simulated or measured. SNR figures are thermal noise only: real limits from clutter and phase noise are unknown until tested.
Assumed: house 22 m away, person 5 m inside (27 m), house block 25 dB and garden wall 25 dB two ways, person 0.3 m2, breathing share -5 dB, antenna leakage 35 dB under transmit.

## Three corrections to the first sums
1. 8 MHz tone steps fold the antennas' own leakage (0 m) onto 18.7 m and 37.5 m: in front of the garden wall and on the back of the house. Use 2.5 MHz steps (repeats at 60 m).
2. 1 microwatt does not do people: -6 dB after 120 s from a 2.8 m pole even with a good receiver.
3. Height is worth more than power for people: over a 2 m wall to a chest 5 m inside costs 13.5 dB one way at 2.8 m, 9 dB at 4 m, 1.6 dB at 6 m (2.45 GHz).

## Numbers the radio must meet
| what | walls | people |
|---|---|---|
| band | 1.6 to 3.2 GHz, permit needed | 2.400 to 2.4835 GHz |
| tones | 641 at 2.5 MHz | 34 at 2.5 MHz, or one 56 MHz block without retuning |
| power | 20 dBm e.i.r.p. (permit) | 25 mW = 14 dBm e.i.r.p. (TDRA radiodetermination line) |
| receive antenna | about 9 dBi, about 20 cm (wideband) | about 14 dBi flat panel, about 17 cm square |
| loudest thing over the person | | 88 dB (face of wall) and 112 dB (leakage) from 2.8 m; 66 and 90 dB from 6 m |
| receiver survives it? | yes: wall -47 to -53 dBm, leakage -23 to -29 dBm | yes, same |
| person SNR, 8 dB noise figure | | 2.8 m: 35 dB in 10 s. 6 m: 57 dB |
| one sweep | at most about 40 ms walking 1 m/s | 4 sweeps a second or more |
| position, along the line of sight (1/16 wave) | 12 mm at 1.5 GHz, 5.9 mm at 3.2 GHz | 7.6 mm at 2.45 GHz; better, stand or land while listening |

## Three families
| number | LibreVNA | USRP B210 | bladeRF 2.0 xA4 | ready module (PulsON P440) |
|---|---|---|---|---|
| output | 0 dBm at most: pass for 2.4 GHz with a 14 dBi transmit antenna | over 10 dBm: pass | +8 dBm: pass | -13 dBm: fail |
| noise | 105 dB typical (85 minimum) under 0 dBm at 10 Hz, so about -115 dBm/Hz: person -16 dB in 10 s from 2.8 m, 6 dB from 6 m: fail; 14 dB from 2.8 m with a 30 dB amplifier: marginal | noise figure under 8 dB: pass | unknown | unknown |
| 112 dB under leakage | 105 dB only at 10 Hz below 2.94 GHz, 60 dB above: fail | 12 bit, not proven: test | same | unknown |
| 641 tones in 40 ms | 10,000 points/s at 50 kHz: 64 ms, but that setting has about 68 dB of range, not 105: fail | retune time unknown | unknown | pass by design (impulse), 3.1 to 4.8 GHz only |
| phase reference | built in | separate transmit and receive oscillators: feed a sample of the output into the second receiver | same | unknown |
| 2.4 GHz people | only with amplifiers | pass on paper | unknown noise | wrong band |

Radar chips at 24, 60 or 77 GHz: fail, they do not get through block.

## Added after the channel (Seal, Raven, Bat, Badger)
- The analyser's range and speed come from different settings: 105 dB needs 10 Hz, 0.1 s a tone, so 34 people tones take 3.4 s, too slow for breathing. It stays the tool for the 1 to 5 m wall test (Seal's point).
- Antennas: at least 20 dB front to back, 25 dB if coated glass or a gate can stand behind (Raven).
- Antennas need both polarisations (two ports or a switch): looking down about 20 degrees, vertical barely reflects off the floor, about 22 dB (Fox, calculated).
- Shake: one wall echo corrects one direction. A drone or hand needs a second ruler direction (Bat, on made-up data) and about 0.1 mm beside a still wall (Badger).
- Block loss at 2.3 GHz was measured at 6.7 dB dry, 7.4 wet (source in seal/block_2g4.md) against 12.5 assumed here, so through two walls the person may be about 20 dB better. One small cinder block wall only.

## Position
RTK (ZED-F9P: 0.01 m horizontal) passes at 1.5 GHz, fails from 2.45 up. UWB tags (DW3000: under 10 cm) fail. The wall face echo gives the distance to that wall far finer than 1 mm in theory (SNR over 60 dB), in one direction only. So: RTK for where along the walk, the wall echo for in and out. To be tested.

## Two units
Each works alone and the pictures are added without phase. No cable, no shared clock; GNSS time to tag data. Coherent pairing would need about 25 ps (7.6 mm) at 2.45 GHz: not over the air with these radios.

## What would prove this wrong before buying
B210 on a bench: cable loop with 90 dB of attenuators plus a leak path at -29 dBm; a 0.3 Hz phase wobble 112 dB under the leak must show in 10 s. If it does not, no SDR hears a person from a 2.8 m pole.

## Law
At 20 m the only listed level we found is 25 mW at 2.4 GHz (line 2400 to 2483.5 MHz, radiodetermination). Wideband wall radar is bound to the wall (EN 302 066, about 1 m, not from aircraft). Walls from 20 m and drones need a police or rescue permit.

## Sources
LibreVNA maker's sheet https://github.com/jankae/LibreVNA/blob/master/Documentation/UserManual/specsheet.pdf ; B210 https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/7161/b200_b210_spec_sheet-3236990.pdf ; bladeRF http://www.nuand.com/bladerf-2-0-micro ; P440 https://mwrf.com/technologies/systems/article/21846660/transceiver-tackles-uwb-technology (seen as a search summary only) ; ZED-F9P https://cdn.sparkfun.com/assets/f/8/d/6/d/ZED-F9P-02B_DataSheet_UBX-21023276.pdf ; DW3000 https://www.qorvo.com/products/p/DW3000 ; TDRA https://tdra.gov.ae/-/media/About/regulations-and-ruling/EN/UWB-and-SRD-Regulations-50.ashx ; EN 302 066 https://www.etsi.org/deliver/etsi_en/302000_302099/302066/02.02.01_60/en_302066v020201p.pdf
