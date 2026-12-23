# What to buy for seeing into a villa from 20 m

**Order nothing before the permit; borrow from the professor's lab first.**

State on 23 December, 12:45. Nothing was bought and no part below has been run by us; every figure about a part is from its shop page or data sheet. The wall rule has not yet passed on houses it had never seen, and walls behind another wall are not readable so far (simulated).

## The design this list is for

Two men, one pole and one radio each. Antennas at 2.8 and 3.3 m, or 0.5 and 1.0 m over the garden wall, and at 4.1 m for the upper floor. Sweep 1.6 to 4.8 GHz. Stops every 10 cm along a tape; the house front's own echo lines the sweeps up (simulated). Knowing the walk to 10 to 20 mm matters only if doors are read with 8 m of walk, which is not proven (calculated; clutter kills the doorway today). The 0.5 to 1.5 GHz band is not on the list: it failed its first look and we found no free part of it in the UAE.

## The list

Ask the lab first for: a network analyser (it can do the wall loss test alone), SMA cables, attenuators, dividers, two software radios, two wideband antennas, a tall stand, a laptop.

### Needed now, for the lab test on cables (no permit needed, but still borrow first)

| part | qty | price each | total | where, and what was checked on 23 December |
|---|---|---|---|---|
| Software radio, Nuand bladeRF 2.0 micro xA4 | 2 | USD 540.00 | 1,080.00 | [Nuand](https://www.nuand.com/product/bladerf-xa4/): page read, price same |
| 30 dB attenuator, Mini-Circuits VAT-30A+ | 6 | USD 25.28 | 151.68 | [DigiKey](https://www.digikey.com/en/products/detail/mini-circuits/VAT-30A/19186461): page refused us, older reading |
| Divider, Mini-Circuits ZFRSC-123-S+ | 2 | USD 126.74 | 253.48 | [DigiKey](https://www.digikey.com/en/products/detail/mini-circuits/ZFRSC-123-S/16682673): refused, older reading (none in stock then, 10 due 24 December) |
| Cable 1 m SMA to SMA, Molex 0732305316 | 5 | USD 17.00 | 85.00 | [DigiKey](https://www.digikey.com/en/products/detail/molex/0732305316/15291714): refused, older reading |
| DigiKey shipping | 1 | USD 75.00 | 75.00 | [rates](https://www.digikey.com/en/help-support/delivery-information/international-shipping-rates?country=AE): refused, older reading |
| Laptop with two USB 3 ports | 1 | own | 0 | |

**Now: USD 1,645**, before Nuand's shipping and any duty. What the test must show is in [desk_test.md](desk_test.md).

### Needed later, for the wall test and the two-man run (after the permit)

| part | qty | price each | total | where, and what was checked |
|---|---|---|---|---|
| Antenna, Sevskiy AN220207-001 (data sheet: 8 to 11 dBi above 1.5 GHz), one to send and one to listen per man | 4 | USD 48.99, plus USD 29 shipping once | 224.96 | [DigiKey](https://www.digikey.com/en/products/detail/sevskiy-gmbh/AN220207-001/22577397): refused, older reading |
| 4 more 1 m cables, 1 more divider, one more DigiKey shipment | | as above | 269.74 | as above |
| Pole, Manfrotto 1004BAC, 1.25 to 3.66 m | 2 | AED 402.68 before VAT | AED 805.36 | [Thomann UAE](https://www.thomann.ae/manfrotto_1004bac_124366_cm_black.htm): page read; reaches 1 m over a garden wall only if the wall is 2.66 m or lower |
| Mast for **4.1 m**: Buddipole 18' mast (1.0 to 5.5 m, 1.62 kg), guy kit, tripod (about 1.8 kg) | 1 | USD 139 + 45 + 119 | 303.00 | [mast](https://www.buddipole.com/16budmas.html), [tripod](https://buddipole.com/budtrip2.html): pages read. No load rating stated, so 1 kg on top is not shown; guy it always; shipping weight not stated |
| Tape on the ground for the walk, with the house front's echo for depth | 1 | own | 0 | see "Where the antenna was" below |
| Long cables from radio to antennas, about 5 m | 4 | not priced | | |
| Second computer with USB 3 | 1 | not priced | | |
| Crossbar, tape, laser distance meter | | not priced | | |

**Later: about USD 798 plus AED 805**, plus shipping of the mast and the lines not priced.

**Where the antenna was.** Reading doors with 8 m of walk needs 10 to 20 mm (calculated; not proven). Cheapest way: stop at tape marks for the place along the house (class II tape: 1.9 mm over 8 m, [rule](https://www.legislation.gov.uk/eudr/2014/32/annex/X/chapter/I/data.pdf)), and take the distance to the house from the front wall's own echo (0.6 mm from sweep to sweep, simulated, walls only; the error against the true distance is not known yet). It breaks when a window or door sits in front of the doorway being read (calculated: the doorway drops to 7 to 10 dB), when a sweep takes over half a second, or if the pole leans more than about 4 cm along the house. Never tried on a real wall.

The mast moves 5 mm: at 4.8 GHz that turns the echo's phase by 58 degrees (calculated). Lined up on the front echo it drops out; without that the doorway falls from 38 to 18 dB (calculated).

Only if the radios or the wall test leave doubt: LibreVNA 2.0 with calibration kit, EUR 1,049.92 ([sdrstore](https://www.sdrstore.eu/test-and-measurement/spectrum-analyzer/librevna-2-0-100khz6ghz-usb-vector-network-analyzer-full-2port-vna-with-calibration-kit/), read, sale price); Nooelec LaNA WB amplifier, USD 64.95 ([Nooelec](https://www.nooelec.com/store/lana-wb.html), read); two Ettus B210 boards instead of the bladeRF, USD 2,483 each ([Ettus](https://www.ettus.com/all-products/ub210-kit/), read).

### Not needed

Position receivers and their antennas (RTK); a third antenna per man (it was for people, and the walking test failed); 0.5 to 1.5 GHz antennas; a dish; drones.

## Before anything sends outdoors

A temporary spectrum authorization from TDRA. 1.6 to 4.8 GHz crosses mobile, satellite navigation, radar and aircraft altimeter bands (4.2 to 4.4 GHz), and our level is far over the ordinary wideband limit. Leaving the busy bands out costs walls (simulated: 0.35 to 0.27 from the west, 0.30 to 0.26 from the street, one house, 1.6 to 4.8 GHz). The question to send, the fees and the times are in [hardware_details.md](hardware_details.md); add 4.2 to 4.8 GHz to what you ask about.
