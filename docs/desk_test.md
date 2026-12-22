# Desk test: first day with the two radios

Nobody on this project has run any radio command below. We own no radio yet. Each command comes from [Nuand's install page](https://github.com/Nuand/bladeRF/wiki/Getting-Started:-Linux) (A), [Nuand's first-use page](https://github.com/Nuand/bladeRF/wiki/Getting-Started%3A-Verifying-Basic-Device-Operation) (B) or [Nuand's command help](https://github.com/Nuand/bladeRF/blob/master/host/utilities/bladeRF-cli/src/cmd/doc/cmd_help.h.in) (C), except the lines marked "ours".

**One rule: cables only. Never screw an antenna on. Outdoor or antenna transmitting needs a TDRA permit.**

## 1. Walls: nothing to do today

People need house wall plus garden wall, one way, at 20 dB or less sitting, 22 walking (calculated). Skip the phone test: it is good to about 6 dB, says go at 14 or under and no at 26 or over, and most block walls (13 to 26) fall between. The test that decides uses one radio and two antennas ([hardware.md](hardware.md)) and needs a TDRA temporary permit first.

## 2. Wake each radio (Ubuntu, one radio at a time)

Paste one line into a terminal and press Enter. `sudo` asks for your password.

| type | you should see | if not |
|---|---|---|
| `sudo add-apt-repository ppa:nuandllc/bladerf` then `sudo apt-get update` (A) | no line starting `E:` | check the internet; A also explains building from source |
| `sudo apt-get install bladerf bladerf-firmware-fx3 bladerf-fpga-hostedxa4` (A) | ends without `E:` | same |
| plug the radio into a blue USB 3 port, then `bladeRF-cli -p` (B) | Backend, Serial, USB Bus, USB Address | other port, other USB cable, then run it with `sudo` in front (ours) |
| `bladeRF-cli -e version -e info` (B) | version numbers and the serial number; FPGA may say not loaded | if it warns the firmware is old: `bladeRF-cli --flash-firmware /usr/share/Nuand/bladeRF/bladeRF_fw.img` (A). Do not unplug while it writes |

## 3. One tone through a cable (checks the wiring, not a pass for the plan)

Screw together, in this order: port **TX1**, attenuator, attenuator, cable, port **RX2**. The attenuators (the small 30 dB barrels) must be in before you transmit.

Make the tone file (ours): `cd /tmp` then `yes "1448,0" | head -n 10000 > tone.csv`. In the same terminal (it has to be in `/tmp`), type `bladeRF-cli -i` (B), then these lines. If a line prints an error, copy it now: `help tx` and `help rx` (C) only work before `quit`.

```
set frequency tx1 1.7005G
set frequency rx2 1.7G
set samplerate 2M
set agc rx2 off
set gain tx1 50
set gain rx2 40
tx config file=tone.csv format=csv repeat=0 channel=1
tx start
rx config file=got.csv format=csv n=100K channel=2
rx start
rx wait
tx stop
quit
```

(B, C.) Find the largest number received (ours): `awk -F, '{a=$1<0?-$1:$1; if(a>m)m=a} END{print m}' got.csv`

**Write that number down** (the next run overwrites the file). Unscrew the cable at RX2, type everything from `bladeRF-cli -i` to the `awk` line again, and write down the second number. **Pass: the first is at least 10 times the second.** (10 is our choice; not measured.)

If it fails, change the two gain lines in the list and run both again:

- First number less than 10 times the second: check each screw joint and that you unscrewed RX2, then use `set gain tx1 60` and `set gain rx2 60`.
- First number near 2047 (the largest possible): use `set gain rx2 20`.

Then do the same with the second radio.

## 4. Tests 0 and 0b: the program

[sweep.py](../tools/radio/sweep.py) has run only with a made-up radio. Once, from your home folder (ours; the Python package is Nuand's): `sudo apt-get install git python3-venv`, `git clone https://github.com/Nuand/bladeRF.git`, `python3 -m venv radio`, `radio/bin/pip install numpy ./bladeRF/host/libraries/libbladeRF_bindings/python`.

Wire it: **TX1**, attenuator, cable, divider input; each divider output, cable, attenuator, port **RX1** and **RX2**. In the project folder type, then answer the question with `cables and attenuators in place`:

`~/radio/bin/python tools/radio/sweep.py --test0 --out test0.csv && ~/radio/bin/python tools/radio/sweep.py --out sweep.csv`

Each run first asks you to unplug the cable at **RX1**, then at **RX2**, and to plug it back; then it takes 5 minutes. You should see `PASS` twice. On `FAIL` buy nothing else and keep the text; for lost tones check the screw joints. Test 0 here uses one radio; the two-radio part is not written.
