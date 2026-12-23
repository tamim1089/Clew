# Desk test: first day with the two radios

Nobody on this project has run anything below on a radio; we own none. Lines marked (A) are from [Nuand's install page](https://github.com/Nuand/bladeRF/wiki/Getting-Started:-Linux), (B) from [Nuand's first-use page](https://github.com/Nuand/bladeRF/wiki/Getting-Started%3A-Verifying-Basic-Device-Operation), the rest are ours. **Cables only. Never screw an antenna on.**

## 1. Before any cable: protect the inputs

Screw one 30 dB attenuator (the small barrel) onto **every port you will use**, and leave it there. TX ports send, RX ports receive. Then the most a receiver input can get from any cable is **-52 dBm; the receiver chip's limit is +2.5 dBm** (calculated from +8 dBm output, Nuand brief; limit: [AD9361 data sheet](https://www.analog.com/media/en/technical-documentation/data-sheets/ad9361.pdf); both seen as search summaries). A bare cable from TX to RX would break the radio.

## 2. Set up once (Ubuntu)

Paste one line into a terminal and press Enter. `sudo` asks for your password. A line starting `E:` or `error` means stop and keep the text.

1. `sudo add-apt-repository ppa:nuandllc/bladerf && sudo apt-get update` (A)
2. `sudo apt-get install bladerf bladerf-firmware-fx3 bladerf-fpga-hostedxa4 git python3-venv` (A, plus two of ours)
3. `cd ~ && git clone https://github.com/Nuand/bladeRF.git && python3 -m venv radio && radio/bin/pip install numpy ./bladeRF/host/libraries/libbladeRF_bindings/python`
4. Plug in both radios (blue USB 3 ports), then `bladeRF-cli -p` (B). You should see two entries, each with a serial number. If one is missing, try another port or cable.
5. If a test says the firmware is old: `bladeRF-cli --flash-firmware /usr/share/Nuand/bladeRF/bladeRF_fw.img` (A). Do not unplug while it writes.

## 3. The tests, in this order

Go to the project folder first. Each command asks you to type `cables and attenuators in place`. The radio whose TX port has a cable is **A**; the other is **B**. A divider is the small box with three sockets; any socket can be the input.

| test | screw together | type (one line) | you should see |
|---|---|---|---|
| 0, two radios step together | A TX1, cable, divider. Divider, cable, B RX1. Divider, cable, B RX2 | `~/radio/bin/python tools/radio/sweep.py --test0` | `PASS` (under a minute) |
| 0b, one radio sweeps (unplug the other) | same three cables, but all on one radio | `~/radio/bin/python tools/radio/sweep.py` | it asks you to unplug RX1, then RX2, and plug back; 5 minutes; `PASS` |
| 1, find a planted line, 72 down | A TX1, cable, divider 1. Divider 1, cable, B RX2. Divider 1, cable, divider 2. A TX2 **with three attenuators**, cable, divider 2. Divider 2, cable, B RX1 | `~/radio/bin/python tools/radio/sweep.py --planted 72` | it asks you to unscrew the TX2 cable at divider 2 halfway; `PASS` |
| 1, the same, 90 down | same as above | `~/radio/bin/python tools/radio/sweep.py --planted 90` | `PASS` |

On `FAIL`: check every screw joint and the table, run it once more, then keep the text and buy nothing else. To see what a pass looks like with no radio: add `--fake`.

A pass on test 1 is easier than the one [hardware_details.md](hardware_details.md) asks for (the line is marked 7.6 Hz away from the main signal, not 0.3 Hz).

## 4. Walls: nothing to do today

Skip the phone test: it is good to about 6 dB, and most block walls fall where it cannot decide. The radio wall test needs antennas and a TDRA permit ([hardware.md](hardware.md)).
