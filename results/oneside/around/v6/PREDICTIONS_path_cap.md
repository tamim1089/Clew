# Path limit per transmitter, written 2026-12-22 09:38 before any run (sim/lab/path_cap.py, G501 back, simulated)
1. Window at x = 9 m, 2.0 m high, 2 million rays, equal shares, limit 1e6 (as scanned): the transmitters want more than 1e6 paths, and the garden copy is under -45 dB.
2. The same with a limit that is not reached: the copy is back at -27 dB (within 3 dB).
3. Window at x = 3 m (copy present in the scan): at or under the limit, copy at -27 dB with both.
4. 4 million rays with 80 percent through (the running setting) also fills the list of 1e6.
If 2 fails, the limit is not the cause.

## Second batch, written 2026-12-22 09:40 before the run
First batch: list full in all three settings (3.0 to 3.8 million wanted). Run 2 crashed, so point 2 is still open. Point 4: list full, garden copy the same with and without the limit at x = 9.1 m.
5. G501 back x 9.1 m, 2 million rays, equal shares, room for all: garden copy within 6 dB of the 4 million ray runs (-17 to -25 dB), against -39 with the limit.
6. Running setting (4 million, 0.8), limit 1e6 against room for all: difference larger than the control (room for all, traced twice) at several depths, because two thirds of the paths were dropped. If the difference is no larger than the control, the G502 scans stay valid.

## Results (simulated), 2026-12-22 09:45
5. Held: garden copy -17 to -25 dB with room for all, -39 with the limit, 2 million rays.
6. The limit changes the scan more than the control (path_cap_cmp.txt): 0.5 to 2 m behind the outer wall the lost part is as strong as the whole echo (within 2 dB) in 7 of 8 windows; the control is 7 to 30 dB weaker than that loss. The G502 scans are void as well and are repeated.
Open: 4 to 7 m deep the control itself is only 3 to 16 dB under the echo, and deeper than 7 m often as strong as the echo. There the 4 million rays are the limit, not the list.
