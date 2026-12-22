# What to buy for seeing into a villa from 20 m

Checked 22 December 2026. Advice only, nothing was bought. "Opened" prices were read on the linked page today. "Not confirmed" means the shop page would not open, and any figure beside it comes from a search result. Nothing here has been measured by us.

**How sure we are.** The first set is what to buy to find out. The full set is only right if the first test passes: the far radio has to hear a person 112 dB under its own leakage, and no datasheet says it can.

## 1. First set: one unit, buy this first

| part, number | qty | price each | weight | shop |
|---|---|---|---|---|
| Software radio, Ettus USRP B210 board (782981-01) | 1 | USD 2,483 opened | 350 g | [Ettus](https://www.ettus.com/all-products/ub210-kit/) |
| Analyser, LibreVNA 2.0 with calibration kit and 2 short cables | 1 | EUR 1,049.92 opened, sale to 27 Dec | not on page | [sdrstore](https://www.sdrstore.eu/test-and-measurement/spectrum-analyzer/librevna-2-0-100khz6ghz-usb-vector-network-analyzer-full-2port-vna-with-calibration-kit/) (bare unit USD 529 on [Tindie](https://www.tindie.com/products/ryanyu/librevna/), no UAE shipping rate) |
| Amplifier for the analyser's receive side, Nooelec LaNA WB, 0.3 to 8 GHz | 1 | USD 64.95 opened | not on page | [Nooelec](https://www.nooelec.com/store/lana-wb.html) |
| 30 dB attenuator, Mini-Circuits VAT-30A+ | 3 | USD 25.28 opened | not on page | [DigiKey](https://www.digikey.com/en/products/detail/mini-circuits/VAT-30A/19186461) |
| Wideband antenna, Sevskiy AN220207-001, 7 to 11 dBi, SMA | 2 | USD 48.99 + 29 shipping opened | not on page | [DigiKey](https://www.digikey.com/en/products/detail/sevskiy-gmbh/AN220207-001/22577397) |
| 2.4 GHz panel for people, L-com HG2414P, 14 dBi (order after test 1 passes) | 1 | USD 98.49 opened | about 430 g (search) | [L-com](https://www.l-com.com/wireless-antenna-24-ghz-14-dbi-flat-panel-antenna-integral-n-female-connector) |
| Cable 1 m SMA to SMA, Molex 0732305316 | 4 | USD 17.00 opened | not on page | [DigiKey](https://www.digikey.com/en/products/detail/molex/0732305316/15291714) |
| Splitter (feeds a copy of the output back), Mini-Circuits ZFRSC-123-S+ | 1 | USD 126.74 opened, none in stock, 10 due 24 Dec | not on page | [DigiKey](https://www.digikey.com/en/products/detail/mini-circuits/ZFRSC-123-S/16682673) |
| Position receiver, SparkFun ZED-F9P SMA breakout | 2 | USD 259.95 opened | 6.8 g | [SparkFun](https://www.sparkfun.com/sparkfun-gps-rtk-sma-breakout-zed-f9p-qwiic.html) |
| Position antenna, SparkFun GPS-15192 | 2 | USD 109.95 opened | 175 g | [SparkFun](https://www.sparkfun.com/gnss-multi-band-magnetic-mount-antenna-5m-sma.html) |
| Pole, Manfrotto 1004BAC, up to 3.66 m | 2 | AED 402.45 opened, before VAT | 2.15 kg | [Thomann UAE](https://www.thomann.ae/manfrotto_1004bac_124366_cm_black.htm) |
| N to SMA adapter for the panel; tape; laser metre | 1 each | not confirmed | | any |
| Laptop with USB 3 | 1 | own one | | |

**Cost: about USD 3,859 plus EUR 1,050 plus AED 805**, including one DigiKey shipment (USD 75, [opened](https://www.digikey.com/en/help-support/delivery-information/international-shipping-rates?country=AE)). Other shops' shipping to the UAE and all duties are not confirmed. SparkFun ships abroad and does not list the UAE as barred ([opened](https://www.sparkfun.com/shipping)).

## 2. Full set, only after the test passes

**Two men** (each has one radio on one pole, plus one position base). Add: 1 B210, 2 Sevskiy antennas, 1 panel, 4 cables, 1 splitter, 1 position receiver and antenna, 1 more DigiKey shipment. **Extra about USD 3,348. Two men in all: about USD 7,207 plus EUR 1,050 plus AED 805.** A second laptop is not priced.

**Two drones** (for walls only; they reuse the two radios, or buy two more for USD 4,966).

| part | qty | price each | note |
|---|---|---|---|
| Holybro X650 development kit | 2 | not confirmed (search showed USD 899) [Holybro](https://holybro.com/products/x650-development-kit) | 2.0 kg, carries 3.1 kg with a 10,000 mAh battery ([opened](https://docs.holybro.com/drone-development-kit/x650-development-kit/overview)) |
| 6S 10,000 mAh battery, XT60 | 4 | not confirmed | |
| Hand controller RadioMaster TX16S and R81 receiver | 2 | not confirmed | sold separately from the kit |
| Raspberry Pi 5, 8 GB | 2 | USD 175 opened [PiShop](https://pishop.us/product/raspberry-pi-5-8gb/) | running the B210 on it is untried |
| 5 V supply from the drone battery | 2 | not confirmed | |

Load per drone: radio 350 g, position parts 180 g, two antennas and computer not weighed. Probably near 1 kg of 3.1 kg (guess). Two warnings. A hovering drone shakes 10 to 16 mm, far too much to hear breathing. Its own control link is at 2.4 GHz, inside our band, so it must be moved or gaps left.

## 3. What each part must do

Numbers from agents/lynx/radio.md (calculated).

| need | number | does the datasheet say so |
|---|---|---|
| receiver noise figure | 8 dB or better | B210: yes, under 8 dB ([sheet](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/7161/b200_b210_spec_sheet-3236990.pdf)) |
| output, walls | 20 dBm after the antenna | B210 over 10 dBm plus 7 to 11 dBi: about yes |
| hear 112 dB under own leakage | people | B210: **not stated** (12 bit, 78 dBc). Test it |
| sweep 641 tones in 40 ms while walking | walls | B210: **not stated**. Test it, or stop and go |
| wall antenna gain 9 dBi | walls | Sevskiy 7 to 11 dBi: partly. Its band (1.2 to 9 GHz) seen in search only |
| people antenna 14 dBi | people | HG2414P: yes |
| weak to the back, 25 dB | both | **not stated** for either antenna. Measure |
| position 12 mm (at 1.5 GHz) | walls | ZED-F9P 10 mm sideways: yes at 1.5 GHz, no above 2.45 |
| horizontal polarisation | drones | mount the antennas turned flat |

**Why the analyser is not the far radio.** Its maker's [spec sheet](https://raw.githubusercontent.com/jankae/LibreVNA/master/Documentation/UserManual/specsheet.pdf) gives 105 dB of range below 2.94 GHz and only 60 dB above (50 worst), at its slowest setting. It is for measuring walls up close and checking the radio.

## 4. First test, one afternoon

Needs written permission to transmit (section 5). A real block wall with a garden wall, or two walls set 2 to 5 m apart. Write the predictions down first.

| # | place and measure | go on | stop: wrong hardware or plan |
|---|---|---|---|
| 1 | Cables only: radio output through attenuators, with a leak path. Listen 10 s | noise at 0.2 to 0.5 per second is 122 dB or more under the leak | less than 112 dB: no people from a pole |
| 2 | Antennas 1 m each side of the **house wall**, then same spacing in air | loss 6 to 15 dB at 2.4 GHz | 19 dB or more: no people at 2.4 GHz |
| 3 | Same through the **garden wall** | 15 dB or less | 20 dB or more: antennas must go above it |
| 4 | Unit **20 m** out, pole 2.8 m, house wall ahead, second wall behind it, then without | second wall 10 dB over the look without it, within 35 cm of the tape | not seen: no rooms from 20 m with this radio |
| 5 | Walk 10 marked points with the position receiver; put the pole back twice | 5 cm or better along the walk; wall distance repeats within 2 cm | worse than 10 cm, or distance off by 3 cm or more |
| 6 | **Person** standing still 5 m inside, 2 minutes; then empty 2 minutes | breathing line 10 dB over the empty run | no line, or a line in the empty run |

Test 1 first: it needs only the radio, attenuators, cables and splitter. If it fails, do not order the panel. The pass numbers for 2 to 6 are chosen from our simulations and can be wrong.

## 5. Law

Sending radio from 20 m into a house, and flying, both need permits in the UAE. The wall radar class in the [TDRA rules](https://tdra.gov.ae/-/media/About/regulations-and-ruling/EN/UWB-and-SRD-Regulations-50.ashx) is for use against the wall (about 1 m) and not from aircraft; at 20 m the only level we found is 25 mW at 2.4 GHz. Drones need [GCAA](https://www.gcaa.gov.ae/en/uas-registration) operating permission. Plan this as police or rescue use with permission, and ask before the first transmission outdoors. Whether customs holds radio parts was not checked.
