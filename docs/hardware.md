# What to buy for seeing into a villa from 20 m

Checked 22 December 2026. Advice only, nothing was bought. "Opened" prices were read on the linked page today. "Not confirmed" means the shop page would not open, and any figure beside it comes from a search result. Nothing here has been measured by us.

**Short answer**
- **Buy first (step A, about USD 911):** one small software radio and a few cables and plugs. No antennas yet.
- **It tests:** on a desk, with a laptop you already have, whether that radio is quiet and steady enough to notice someone breathing behind walls. If not, little money is lost.
- **After that (step B, about USD 1,105 plus EUR 1,050 plus AED 805):** antennas, poles, position receivers and a meter, then one afternoon against a real wall from 20 m.
- **Much later:** a second set for the second man. Drones last, and only for walls.
- **Do not buy:** drones now, a second radio now, 24 to 77 GHz radar kits (they do not pass block), or anything sold as "sees through walls" with no published numbers.

**How sure we are.** The first set is what to buy to find out. The full set is only right if the first test passes: the far radio has to hear a person 112 dB under its own leakage, and no datasheet says it can.

## 1. First set: one unit, in two steps

### Step A: only what test 1 needs

| part, number | qty | price each | weight | shop |
|---|---|---|---|---|
| Software radio, Nuand bladeRF 2.0 micro xA4 | 1 | USD 540 opened | 363 g | [Nuand](https://www.nuand.com/product/bladerf-xa4/) |
| 30 dB attenuator, Mini-Circuits VAT-30A+ | 4 | USD 25.28 opened | not on page | [DigiKey](https://www.digikey.com/en/products/detail/mini-circuits/VAT-30A/19186461) |
| Splitter (feeds a copy of the output back), Mini-Circuits ZFRSC-123-S+ | 1 | USD 126.74 opened, none in stock, 10 due 24 Dec | not on page | [DigiKey](https://www.digikey.com/en/products/detail/mini-circuits/ZFRSC-123-S/16682673) |
| Cable 1 m SMA to SMA, Molex 0732305316 | 4 | USD 17.00 opened | not on page | [DigiKey](https://www.digikey.com/en/products/detail/molex/0732305316/15291714) |

**Step A: about USD 911**, with one DigiKey shipment (USD 75, [opened](https://www.digikey.com/en/help-support/delivery-information/international-shipping-rates?country=AE)). Nuand's shipping to the UAE is not stated.

We start with the cheaper radio because test 1 measures exactly what we need from it. Its noise figure is **not published**. If it fails test 1, do not give up: try the [Ettus USRP B210](https://www.ettus.com/all-products/ub210-kit/) (USD 2,483 opened, 350 g, noise figure under 8 dB). If the B210 fails too, people cannot be heard from a pole.

### Step B: only after test 1 passes

| part, number | qty | price each | weight | shop |
|---|---|---|---|---|
| Analyser, LibreVNA 2.0 with calibration kit and 2 short cables | 1 | EUR 1,049.92 opened, sale to 27 Dec | not on page | [sdrstore](https://www.sdrstore.eu/test-and-measurement/spectrum-analyzer/librevna-2-0-100khz6ghz-usb-vector-network-analyzer-full-2port-vna-with-calibration-kit/) (bare unit USD 529 on [Tindie](https://www.tindie.com/products/ryanyu/librevna/), no UAE shipping rate) |
| Amplifier for the analyser's receive side, Nooelec LaNA WB, 0.3 to 8 GHz | 1 | USD 64.95 opened | not on page | [Nooelec](https://www.nooelec.com/store/lana-wb.html) |
| Wideband antenna, Sevskiy AN220207-001, flat board 27 x 21 cm, 8 to 11 dBi above 1.5 GHz | 2 | USD 48.99 + 29 shipping opened | 200 g | [DigiKey](https://www.digikey.com/en/products/detail/sevskiy-gmbh/AN220207-001/22577397), [maker sheet](https://docs.sevskiy.com/datasheets/download.php?file=AN220207-001.pdf) |
| 2.4 GHz panel for people, L-com HG2414P, 14 dBi  | 1 | USD 98.49 opened | 430 g | [L-com](https://www.l-com.com/wireless-antenna-24-ghz-14-dbi-flat-panel-antenna-integral-n-female-connector) |
| Position receiver, SparkFun ZED-F9P SMA breakout | 2 | USD 259.95 opened | 6.8 g | [SparkFun](https://www.sparkfun.com/sparkfun-gps-rtk-sma-breakout-zed-f9p-qwiic.html) |
| Position antenna, SparkFun GPS-15192 | 2 | USD 109.95 opened | 175 g | [SparkFun](https://www.sparkfun.com/gnss-multi-band-magnetic-mount-antenna-5m-sma.html) |
| Pole, Manfrotto 1004BAC, up to 3.66 m | 2 | AED 402.45 opened, before VAT | 2.15 kg | [Thomann UAE](https://www.thomann.ae/manfrotto_1004bac_124366_cm_black.htm) |
| N to SMA adapter for the panel; tape; laser metre | 1 each | not confirmed | | any |
| Laptop with USB 3 | 1 | own one | | |

**Step B: about USD 1,105 plus EUR 1,050 plus AED 805**, with one more DigiKey shipment. Other shipping and all duties are not confirmed. SparkFun ships abroad and does not list the UAE as barred ([opened](https://www.sparkfun.com/shipping)).

## 2. Full set, only after the afternoon test passes

**Two men** (one radio and one pole each, plus one position base). Add: 1 radio of the kind that passed, 2 antennas, 1 panel, 4 cables, 1 splitter, 1 position receiver and antenna, 1 DigiKey shipment. **Extra about USD 1,405 with the bladeRF, 3,348 with the B210.** A second laptop is not priced.

**Two drones** (walls only; they reuse the two radios and antennas).

| part | qty | price each | note |
|---|---|---|---|
| Holybro X650 development kit | 2 | **not confirmed**: the maker's shop would not open (search: USD 899) | 2.0 kg, carries 3.1 kg with a 10,000 mAh battery ([opened](https://docs.holybro.com/drone-development-kit/x650-development-kit/overview)) |
| 6S 10,000 mAh battery, Tattu 30C | 4 | USD 216.99 opened, shown both as out of stock and on sale | 1.35 kg; plug is EC5, the drone wants XT60, so an adapter. [shop](https://genstattu.com/ta-30c-10000-6s1p-ec5.html) |
| Hand controller RadioMaster TX16S and R81 receiver | 2 | **not confirmed** (search: about USD 220 and 17) | sold separately from the kit |
| Raspberry Pi 5, 8 GB | 2 | USD 175 opened, [PiShop](https://pishop.us/product/raspberry-pi-5-8gb/) | running the radio on it is untried |
| 5 V, 5 A supply that takes 25 V | 2 | **not confirmed** | |

**Mounting the antennas flat (horizontal).** Calculated: looking down about 20 degrees, an upright (vertical) wave barely bounces off the floor, and a flat one does about 22 dB better. Screw each antenna board flat like a tray, by its four holes, under the drone, the narrow slot end pointing sideways at the house, tipped 20 degrees down. One sends, one listens, about 30 cm apart. The drone keeps that side turned to the house. The propellers are carbon and turn just above; what they do to the signal is untested. On a man's pole the same boards turn upright or flat by hand, two passes. The 2.4 GHz panel can be turned either way (maker's sheet).

Load per drone: radio 363 g, two antennas 400 g, position parts 180 g, computer and supply not weighed: about 1.1 kg of 3.1 kg. A hovering drone shakes 10 to 16 mm, far too much to hear breathing. Its own control link is at 2.4 GHz, inside our band, so move it or leave a gap.

## 3. What each part must do

Numbers from debate/agents/lynx/radio.md (calculated). Tone step **2.5 MHz**: 4 MHz or closer is needed so echoes do not fold back into the house.

| need | number | does the datasheet say so |
|---|---|---|
| receiver noise figure | 8 dB or better | bladeRF: **not stated**. B210: yes, under 8 dB ([sheet](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/7161/b200_b210_spec_sheet-3236990.pdf)) |
| output, walls | 20 dBm after the antenna | bladeRF +8 dBm plus 8 dBi: about 16, a little short. B210 over 10: yes |
| steadiness (next table) | people | **not stated** for either radio |
| wall antenna gain 9 dBi | walls | AN220207: 8 to 11 above 1.5 GHz: yes |
| people antenna 14 dBi | people | HG2414P: yes |
| weak to the back, 25 dB | both | **No.** AN220207 is 13 to 28 dB from 2 to 3.6 GHz (read off the maker's plot). HG2414P: not stated. Put a metal plate behind and measure |
| position 12 mm (at 1.5 GHz) | walls | ZED-F9P 10 mm sideways: yes at 1.5 GHz, no above 2.45 |

**The 112 dB question.** The radio's own leak is 112 dB stronger than a person. But the radio can sort echoes by distance, and the leak is at 0 m while the person is at 27 m. Calculated (sim/lab/seal_gate.py, 90 dB weighting):

| strong echo | over the person | 57.5 MHz, one tuning | 85 MHz, two tunings that wobble alike |
|---|---|---|---|
| leak at the antennas | 112 dB | pushed down 92 | pushed down 91 |
| house front wall, 5 m before the person | 88 dB | pushed down only 15 | pushed down 38 |

So the front wall is the hard one, not the leak: the radio must hold that echo steady to about 83 dB (one tuning) or 60 dB (two), with 10 dB spare. If every tone wobbles on its own after retuning, sorting by distance gives only 12 dB. A swaying pole moves the wall echo far more than this, so each look must be divided by the front wall's own echo. Whether that works is untested.

**Why the analyser is not the far radio.** Its maker's [spec sheet](https://raw.githubusercontent.com/jankae/LibreVNA/master/Documentation/UserManual/specsheet.pdf) gives 105 dB of range below 2.94 GHz and only 60 dB above (50 worst), at its slowest setting. It is for measuring walls up close and checking the radio.

## 4. First test, one afternoon

Needs written permission to transmit (section 5). A real block wall with a garden wall, or two walls set 2 to 5 m apart. Write the predictions down first.

| # | place and measure | go on | stop: wrong hardware or plan |
|---|---|---|---|
| 1a | Step A, cables only: output split into a reference and a leak path through attenuators. 10 s. Look at the leak's noise at a 27 m distance, 0.2 to 0.5 per second | 122 dB or more under the leak | less than 112 dB |
| 1b | Same run: leak divided by the reference, its wobble at 0.2 to 0.5 per second | 83 dB or more under | less than 60 dB: no people from a pole (try the B210 first) |
| 2 | Antennas 1 m each side of the **house wall**, then same spacing in air | loss 6 to 15 dB at 2.4 GHz | 19 dB or more: no people at 2.4 GHz |
| 3 | Same through the **garden wall** | 15 dB or less | 20 dB or more: antennas must go above it |
| 4 | Unit **20 m** out, pole 2.8 m, house wall ahead, second wall behind it, then without | second wall 10 dB over the look without it, within 35 cm of the tape | not seen: no rooms from 20 m with this radio |
| 5 | Walk 10 marked points with the position receiver; put the pole back twice | 5 cm or better along the walk; wall distance repeats within 2 cm | worse than 10 cm, or distance off by 3 cm or more |
| 6 | **Person** standing still 5 m inside, 2 minutes; then empty 2 minutes | breathing line 10 dB over the empty run | no line, or a line in the empty run |

Step A does not yet include a way to plant a known wobble 112 dB down and see the radio find it; without that, a quiet result could also mean the radio is deaf to it. The part for this is not chosen.

Test 1 needs only step A. Buy step B after it passes. The pass numbers for 2 to 6 are chosen from our simulations and can be wrong.

## 5. Law

Sending radio from 20 m into a house, and flying, both need permits in the UAE. The wall radar class in the [TDRA rules](https://tdra.gov.ae/-/media/About/regulations-and-ruling/EN/UWB-and-SRD-Regulations-50.ashx) is for use against the wall (about 1 m) and not from aircraft; at 20 m the only level we found is 25 mW at 2.4 GHz. Drones need [GCAA](https://www.gcaa.gov.ae/en/uas-registration) operating permission. Plan this as police or rescue use with permission, and ask before the first transmission outdoors. Whether customs holds radio parts was not checked.
