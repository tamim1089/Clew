# G. Buy list for the first hardware step (Kit 1 bench radar, Kit 2 later)

Written 2026-12-12, 01:00 to 01:20 local, by a purchasing research agent. Nothing has been bought and no seller has been contacted. Status labels on sources: [read full], [abstract only], [search summary]. Status labels on numbers: datasheet, measured (by others, with source), modelled (my arithmetic), assumed.

## Lead check and decision (2026-12-12, 01:40)

Checked outside the agent:
- LibreVNA spec sheet downloaded and read: S21 dynamic range 85 dB min, 105 dB typ (5 to 2940 MHz) and 50 min, 60 typ (above 2940 MHz) at 10 Hz IF bandwidth and 0 dBm; output -40 to 0 dBm, maximum falling with frequency; 10k points/s at 50 kHz IF bandwidth. Matches the table below.
- E1 (KU Leuven, NDT 4(1):6) page fetched: it names the LibreVNA as the radar, the ZX60-83LN-S+ adding 20 dB, and the 9.17 cm figure. Matches.
- Bench model with these numbers (`sim/bench_librevna.py`, `results/oneside/bench_librevna.json`, modelled in Sionna with the villa's NIST-fitted block): a breathing person (5 mm) 2 m behind 200 mm hollow block, two LP0965 0.3 m apart, 0.3 m from the wall, 1 kHz IF bandwidth, 10 s of sweeps:
  - typical spec: 22 to 33 dB SNR in every band and setting (detection needs about 13 dB);
  - worst-case spec: 13 dB in 1.6 to 2.94 GHz (borderline), 8 to 9 dB above 2.94 GHz (fails), 11 dB full band;
  - leakage drift (1e-3 or 1e-2) made no difference; trace jitter of 0.1 degree cost up to 10 dB at typical spec.
- With the +20 dB LNA the worst case clears, but the antenna-to-antenna leakage at 0.3 m spacing would reach about +1.5 dBm at the VNA input against its -10 dBm limit. Fix: 1 m antenna spacing, absorber between the antennas, or 10 to 12 dB less output power (the lower band still has margin).

Decision proposed (yours to approve; nothing ordered):
- Buy: the minimum kit plus the ZX60-83LN-S+ LNA. About USD 1,707 (AED 6,270) with checked prices where the agent had them. Add the AN-77 absorber (USD 334, 0 in stock until 4 Jan 2027) only if 1 m antenna spacing is not possible.
- Do not buy yet: the Vivaldis, the switch board, Kit 2. The first afternoon (bench tests 1 to 3 below) decides whether the LibreVNA's real floor and trace jitter match the model. If the leftover after subtracting 100 repeat sweeps is more than about 20 dB above the predicted person echo with the LNA in place, return to the bladeRF option.
- Before the VNA transmits through a wall: written question to TDRA about test use.

## Summary table (Kit 1, bench stepped-frequency radar, milestone M7)

Prices checked 2026-12-12 unless a date is given. "Min" and "Comf" say which kit the line belongs to.

| Item | Model | Why this one | Price (date) | Seller shipping to UAE | Evidence it works | Risk |
|---|---|---|---|---|---|---|
| Radio (min, comf) | LibreVNA, plain unit (skip reseller "2.0" packages) | Covers 1.6 to 4.8 GHz; datasheet gives dynamic range at a stated IF bandwidth; the only low-cost VNA found in a published radar paper; Python control over TCP; no code needed for the first sweep | USD 650 HamGeek; about EUR 700 (KU Leuven, 2026); USD 700 (CMU, 2026); EUR 545.56 SDRstore (12 Oct 2026) | HamGeek ships from China by 4PX, 10 to 20 days, rate shown at checkout; SDRstore and eleshop.eu in the EU (UAE rates not checked) | E1 used it as a stepped-frequency radar, 9.17 cm range resolution [read full]; E2 Python S21 control [read full] | Above 2.94 GHz only 50 dB min, 60 dB typ, set by port isolation; the author says reseller "2.0" boards are not his design |
| Antennas (min, comf) | Ettus LP0965 log-periodic, 850 MHz to 6.5 GHz, 5 to 6 dBi, SMA: 2 in min, 4 in comf | Same antenna Wi-Vi used through concrete; stocked at Digi-Key | USD 111 each (Ettus) | Digi-Key, USD 75 flat to UAE | E3: people seen behind 8 in concrete and 6 in hollow walls [read full] | Phase centre moves with frequency; only 6 dBi |
| Antennas (comf) | RFspace UWB-2 Vivaldi, 600 to 6000 MHz, 10 dBi at 2.4 GHz, 12 dBi at 3.5 GHz, SMA: 2 | 8 to 12 dB more two-way gain than LP0965 where the VNA is weakest | EUR 179 each incl. VAT (WiMo) | WiMo, Germany (UAE shipping not checked) | Vivaldi family with VNA through walls: E4 [search summary], E7, E9 [read full]; exact model unproven | 1 kg each; needs its own tripod |
| Cables (min 4, comf 6) | Mini-Circuits FL141-24SM+, 0.6 m SMA hand-flex | The cable KU Leuven used with LibreVNA, up to 0.9 dB each | about USD 31 each at 25 pcs (single price not found) | Digi-Key, Mini-Circuits | E1 [read full] | Moving cables shift phase: mount VNA on the carriage |
| Adapters and cal (min, comf) | SMA barrels, right angles; optional SMA open-short-load kit | Join parts; check cables | not priced (assumed USD 40) | Digi-Key | none needed; unproven by the rule | low |
| LNA and PA (comf) | Mini-Circuits ZX60-83LN-S+ (about 20 dB) and ZJL-7G+ (about 10 dB) | KU Leuven's fix for the weak upper band | about USD 236 and USD 198 | Digi-Key, Mini-Circuits | E1 [read full] | Port 2 must stay below -10 dBm; at 0.3 m the wall echo plus LNA reaches it |
| RF switch (comf) | ADI EV1HMC7992LP3D, SP4T, 100 MHz to 6 GHz | Cheapest 6 GHz SP4T found, for 1 transmit by 4 receive | EUR 247.30 ex VAT (Digi-Key DE) | Digi-Key | SP4T plus VNA plus Vivaldi through a wall: E4 [search summary]; exact board unproven | Needs logic lines and a supply; turnkey USB-SP4T-63 is USD 763.58 |
| Linear rail (min, comf) | VEVOR 1000 mm SFU1605 ball-screw stage with NEMA stepper (CFJD40-1605-C-1000-FW57) | 0.025 mm per full step (modelled): fine for mm steps and SAR spacing | USD 269.99 Amazon US (21 Jan 2026, stroke unconfirmed); 336.90 Newegg CA (currency not stated) | Newegg has a UAE site; Amazon (not checked) | Rail SAR: E10 [search summary]; track of 29 positions: E9 | Driver and controller may be extra (assumed USD 30) |
| Absorber (comf) | Laird ECCOSORB AN-77, 610 x 610 x 57 mm, rated above 1.2 GHz | Lowest AN grade that covers 1.6 GHz | USD 333.69 (Digi-Key US; 0 in stock, 1 due 4 Jan 2027) | Digi-Key | Datasheet names antenna shrouding [search summary]; no radar paper: unproven | Stock |
| Tripods (min 2, comf 3) | Camera tripod, 1/4-20 thread, above 1 kg load | Hold antennas at chest height | not priced (assumed USD 30 each) | Amazon.ae, Noon (not checked) | mechanical; unproven by the rule | low |
| Fallback radio (optional) | bladeRF 2.0 micro xA4 | +8 dBm out and two receivers for a phase reference, if bench test 2 fails | USD 540 (Nuand) | Nuand (international shipping not stated) | bladeRF breathing behind brick at one 2 GHz tone: E7 [read full]; forum stepped sweep: E8 | You write the sweep; 0.6 to 5.6 ms per step |

Ruled out: NanoVNA V2 Plus4, Plus4 Pro and SV4401A stop at 4.4 GHz. HackRF One is half duplex. ADALM-Pluto officially stops at 3.8 GHz (USD 229.86 at Digi-Key US). USRP B210 works (E6) but costs about USD 2,387. LiteVNA 64 and SV6301A reach 6.3 GHz but also drop above 3 GHz (over 50 dB and 65 dB quoted, IF bandwidth not stated) and have no radar evidence.

## Kit 1 totals

USD to AED uses the fixed peg of 3.6725. EUR items use an assumed 1.10 USD per EUR; check the rate on the day. Shipping counts one Digi-Key order (USD 75). Customs duty, VAT and other sellers' shipping are not included.

- Minimum, about USD 1,471 (about AED 5,400): LibreVNA, 2 LP0965, 4 FL141-24SM+, adapters (assumed USD 40), VEVOR stage plus driver (assumed USD 30), 2 tripods (assumed USD 60), Digi-Key shipping. Checked prices alone come to USD 1,341. This kit can run the millimetre wall-phase test and the 1.6 to 2.94 GHz half of the person test.
- Comfortable, about USD 3,219 (about AED 11,820): the minimum, plus 2 more LP0965, 2 RFspace UWB-2, the LNA and PA, the HMC7992 switch board, 2 more cables, the AN-77 absorber and a third tripod. Adding the bladeRF fallback brings it to about USD 3,759 (about AED 13,800).

Top risk: the LibreVNA's 50 to 60 dB isolation floor above 2.94 GHz. A person behind 200 mm block at 4 GHz comes out 17 to 29 dB under that floor (modelled), so the upper half of the band works only if the leakage is steady enough to subtract, or after the external LNA. Bench test 2 in the link section checks this on day one.

## Link numbers for the chosen VNA (LibreVNA)

Plug these into the simulation. "Datasheet" means the LibreVNA spec sheet or manual; "modelled" means my arithmetic from those numbers; "assumed" means a planning value to replace with a bench reading.

| Quantity | Value | Status |
|---|---|---|
| Output power, 1.6 to 2.94 GHz | 0 dBm maximum (range -40 to 0 dBm) | datasheet |
| Output power, 2.94 to 4.8 GHz | use -10 dBm; the sheet says maximum power drops with frequency, and the README gives about -42 to -10 dBm for the attenuator | assumed until measured |
| Linear input limit, any port | -10 dBm | datasheet (manual 3.3) |
| S21 dynamic range, 5 to 2940 MHz, 10 Hz IFBW, 0 dBm out | 85 dB min, 105 dB typ | datasheet |
| S21 dynamic range, above 2940 MHz, 10 Hz IFBW, 0 dBm out | 50 dB min, 60 dB typ | datasheet |
| Floor below 2.94 GHz at 10 Hz / 1 kHz / 10 kHz IFBW | typ -105 / -85 / -75 dBm; worst -85 / -65 / -55 dBm | modelled: 0 dBm minus dynamic range, plus 10 dB per decade of IFBW |
| Floor above 2.94 GHz | about -60 dBm typ, -50 dBm worst, for 0 dBm out, and it does not drop with narrower IFBW; the manual says port isolation sets it | datasheet plus manual; model it as a fixed leakage term in S21 |
| Sweep speed | 10,000 points/s at 50 kHz IFBW | datasheet |
| 201 points, 1.6 to 4.8 GHz | about 20 ms at 50 kHz IFBW; at least 0.20 s at 1 kHz; at least 2.0 s at 100 Hz | modelled lower bounds, USB and software time not included |
| 801 points, 1.6 to 4.8 GHz | about 80 ms at 50 kHz IFBW; at least 0.80 s at 1 kHz; at least 8.0 s at 100 Hz | modelled lower bounds |
| Frequency step and unambiguous range | 201 points: 16 MHz, 9.37 m; 801 points: 4 MHz, 37.5 m | modelled, c/(2 step) |
| Range resolution, 3.2 GHz span | 4.68 cm in air | modelled, c/(2B) |
| Wall echo phase per millimetre of panel motion (two-way) | 3.84 deg at 1.6 GHz, 7.69 deg at 3.2 GHz, 11.53 deg at 4.8 GHz | modelled |

Example budget with the numbers above (modelled; person RCS -3 dBsm, range 2 m, 6 dBi antennas and 0.3 m standoff are assumed; two-way wall loss 22.6 dB near 2 GHz and 30 dB at 3 to 5 GHz from the NIST block figures in A_hardware.md):
- 2.4 GHz, 0 dBm out: person echo about -77 dBm against a -85 dBm typical floor at 1 kHz IFBW, so +8 dB per point before adding up 201 points (+23 dB if they add coherently). Workable.
- 4.0 GHz, -10 dBm out: person echo about -99 dBm with 6 dBi antennas, -87 dBm with 12 dBi. The fixed leakage sits near -70 dBm if it scales with output power (assumed). The person is 17 to 29 dB under a static term, so detection above 3 GHz depends on how steady that leakage is from sweep to sweep. A steady term subtracts out; drift does not. The external LNA lifts the echo above the internal leakage, which is why KU Leuven added it.
- Wall echo at 0.3 m standoff: about -31 dBm at 2.4 GHz and -45 dBm at 4 GHz (reflection -7 dB assumed). Its SNR at 1 kHz IFBW is about 54 dB at 2.4 GHz, which gives phase noise near 0.08 deg, about 0.01 to 0.02 mm (modelled). So for the millimetre phase goal the VNA is not the limit; moving cables and stage accuracy are.
- With the +20 dB LNA, the 2.4 GHz wall echo reaches about -11 dBm, at the -10 dBm linear limit. Use the LNA with at least 0.5 m standoff or lower output power.

First bench test on arrival (settles the top risk in one afternoon):
1. Terminate both ports. Sweep 1.6 to 4.8 GHz, 201 points, at 10 Hz, 1 kHz and 10 kHz IFBW. Record the S21 floor and the real sweep time for each.
2. Take 100 repeat sweeps with the antennas facing an empty room. Subtract the mean. The leftover above 2.94 GHz is the real floor for a person behind a wall. If it is more than about 20 dB above the person echo estimate, add the LNA; if still short, move to the bladeRF.
3. Put the antennas on the stage in front of the block wall and step 1 mm at a time. Compare the wall echo phase with 7.69 deg per mm at 3.2 GHz.

## Per-part notes

### N1. The radio: VNA and SDR candidates over 1.6 to 4.8 GHz

The 4.8 GHz top edge removes three candidates. NanoVNA V2 Plus4, V2 Plus4 Pro and SV4401A all stop at 4.4 GHz, so they cannot sweep to 4.8 GHz. They would only fit a 1.6 to 4.4 GHz test.

| Candidate | Range | Dynamic range (datasheet, with IF bandwidth) | Output power | Points and speed | Python on Linux | Price (date, seller) | Known faults |
|---|---|---|---|---|---|---|---|
| LibreVNA (2-port, USB) | 100 kHz to 6 GHz | S21 at 10 Hz IFBW, 0 dBm stimulus: 85 dB min, 105 dB typ from 5 to 2940 MHz; 50 dB min, 60 dB typ above 2940 MHz | spec sheet: -40 to 0 dBm, maximum drops with frequency; project README: digital attenuator about -42 to -10 dBm | 2 to 4501 points; 10,000 points/s at 50 kHz IFBW; IFBW 10 Hz to 50 kHz | yes: LibreVNA-GUI runs on Linux and takes SCPI over a TCP socket; KU Leuven drove it from Python 3.11 on a Raspberry Pi 5 | about 700 EUR (KU Leuven, 2026); USD 650 HamGeek (ships by 4PX, 10 to 20 days); about 360 EUR ex VAT eleshop.eu (temporary price, to 30 Nov 2026); USD 698 eBay | weak above 2.94 GHz (designer: "decreases sharply at around 3 GHz"); specs marked preliminary; "LibreVNA 2.0" listings from resellers are a different package at about double the price; some marketplace listings are far above normal (USD 2,849 on Fruugo) |
| LiteVNA 64 | 50 kHz to 6.3 GHz | over 70 dB below 3 GHz, over 50 dB at 3 GHz and above (calibrated; IFBW not stated in the guide) | not found | 10 to 1001 points on screen, 1 to 1024 over USB; over 550 points/s at averaging 1 | serial protocol shared with NanoVNA V2 (assumed from the family; not checked) | not checked with a dated price | same weakness above 3 GHz; many clone sellers of the NanoVNA family |
| SV6301A | 1 MHz to 6.3 GHz | S21 75 dB below 3 GHz, 65 dB above 3 GHz (reseller datasheet, IFBW not stated) | not found | not found | not checked | USD 898 ex VAT, Seeed Studio | reseller figures only |
| NanoVNA V2 Plus4 / Plus4 Pro | 50 kHz to 4.4 GHz | 90 dB at 1 GHz with AVG 20; sellers quote 70 to 80 dB to 3 GHz | ADF4350 source, level adjustable; no dBm figure found | about 400 points/s (HamGeek) | yes (USB serial, NanoVNA-Saver) | not needed: out of band | stops at 4.4 GHz; many fakes in the NanoVNA family |
| SV4401A | 50 kHz to 4.4 GHz | 100 dB (Newegg listing, no datasheet found) | not found | not found | not checked | USD 716.99, Newegg Business | stops at 4.4 GHz |
| bladeRF 2.0 micro xA4 (SDR) | 47 MHz to 6 GHz, 2 TX and 2 RX, 61.44 MS/s | no VNA-style figure; you build the radar yourself | +8 dBm CW (Nuand spec table) | retune 5.6 ms per step with immediate retune, 0.6 ms with scheduled retunes (one forum user, 100 to 200 steps) | yes: libbladeRF has Python bindings and SoapySDR | USD 540, Nuand store (checked 2026-12-12) | you write the stepped sweep; random LO phase after each retune needs a reference channel; one reseller lists it as retired |
| USRP B210 (SDR) | 70 MHz to 6 GHz, 2x2 | as bladeRF | not checked | not checked | yes (UHD Python API) | USD 2,387 board only at Ettus (search summary, 2026-12-11, in A_hardware.md) | price |
| HackRF One (SDR) | 1 MHz to 6 GHz | half duplex: it cannot transmit and receive at once, so one board cannot measure S21 | 0 to 10 dBm up to 4 GHz (GSG docs) | not checked | yes | USD 350 (CMU course table, 2026) | half duplex makes it unfit for this job |
| ADALM-Pluto (SDR) | 325 MHz to 3.8 GHz official | as bladeRF | not checked | not checked | yes (pyadi-iio) | USD 229.86, Digi-Key US (ships to UAE) | official range stops at 3.8 GHz; the wider range needs an unofficial firmware change |

Choice: LibreVNA as the Kit 1 radio. Reasons, in order:
1. It covers 1.6 to 4.8 GHz with two separate receivers, and its datasheet states dynamic range at a given IF bandwidth. LiteVNA 64 and SV6301A also reach 6.3 GHz, but their sheets give no IF bandwidth and I found no radar use. SV6301A quotes 65 dB above 3 GHz (reseller sheet) at USD 898; it is the second choice if LibreVNA stock fails.
2. A 2026 peer-reviewed paper used exactly this unit as a stepped-frequency radar, controlled from Python over TCP, with 2 GHz of bandwidth and a measured 9.17 cm range resolution (evidence E1 below).
3. No code is needed to get a first sweep; the bladeRF route needs a custom sweep, retune timing and a phase reference before the first useful number.

The weak point is the upper half of our band. Above 2.94 GHz the datasheet gives only 50 dB minimum, 60 dB typical, at 10 Hz IFBW. KU Leuven met the same limit and added a power amplifier (Mini-Circuits ZJL-7G+, about 10 dB) on the transmit side and an LNA (Mini-Circuits ZX60-83LN-S+, about 20 dB) on the receive side. I copy that fix into the comfortable kit. The LibreVNA manual (section 3.3) says that above roughly 3 GHz the floor is set by isolation between the ports, and a narrower IF bandwidth no longer lowers it. So it is a leakage term inside the box. A steady leakage term subtracts out with the background; whatever drifts from sweep to sweep stays. External amplifiers lift the echo above that fixed leakage. Bench test 2 (Link numbers section) measures how much stays.

Sources:
- LibreVNA spec sheet, https://raw.githubusercontent.com/jankae/LibreVNA/master/Documentation/UserManual/specsheet.pdf [read full; checked 2026-12-12]
- LibreVNA README, https://github.com/jankae/LibreVNA [read full via fetch summary; checked 2026-12-12]
- EEVblog thread "LibreVNA performance", jankae, 8 Dec 2021, https://www.eevblog.com/forum/testgear/librevna-performance/ [read full via fetch summary; checked 2026-12-12]
- HamGeek LibreVNA listing, https://www.hgeek.com/products/hamgeek-librevna-2-0-upgraded-version-100khz-6ghz-portable-vector-network-analyzer-usb-based-full-2-port-vna [search summary; checked 2026-12-12]
- eleshop.eu, https://eleshop.eu/librevna-2-ports-full-vna-100khz-6ghz.html [search summary; checked 2026-12-12]
- SDRstore, LibreVNA against LibreVNA 2.0, https://www.sdrstore.eu/librevna-vs-librevna-2-0/ [search summary; checked 2026-12-12]
- LiteVNA user guide, https://www.rcscomponents.kiev.ua/datasheets/LiteVNA_User-Guide.pdf [search summary; checked 2026-12-12]
- SV6301A sheet at Seeed, https://files.seeedstudio.com/Bazaar/product_pdf/109990525.pdf [search summary; checked 2026-12-12]
- NanoVNA V2 Plus4 at Tindie (HCXQS/NanoRFE), https://www.tindie.com/products/hcxqsgroup/4-nanovna-v2-plus4/ and HamGeek, https://www.hgeek.com/products/hamgeek-nanovna-v2-plus4-series-vector-network-analyzer-vna-50khz-4ghz-antenna-analyzer-with-4-display [search summary; checked 2026-12-12]
- SV4401A at Newegg Business, https://www.neweggbusiness.com/p/9B-0Z2-06S3-008Y4 [search summary; checked 2026-12-12]
- bladeRF 2.0 micro, Nuand store, https://www.nuand.com/product-category/bladerf-2-0-micro/ [read full via fetch summary; checked 2026-12-12]; +8 dBm CW from https://www.nuand.com/?p=9599 [search summary; checked 2026-12-12]
- bladeRF retune times, Nuand forum user "dritory", Jan 2022 and Jan 2025, https://nuand.com/forums/viewtopic.php?p=19492 [read full via fetch summary; checked 2026-12-12]
- ADALM-PLUTO at Digi-Key, https://www.digikey.com/en/products/detail/analog-devices-inc/ADALM-PLUTO/6624230 [search summary; checked 2026-12-12]
- HackRF One docs, https://hackrf.readthedocs.io/en/latest/hackrf_one.html [read full via fetch summary; checked 2026-12-12]
- libbladeRF quick tune and scheduled retune, https://nuand.com/libbladeRF-doc/v2.5.0/tuning.html [search summary; checked 2026-12-12]

### N2. Antennas

Minimum: two Ettus LP0965 log-periodic PCB antennas. 850 MHz to 6.5 GHz, 5 to 6 dBi, SMA supplied but it must be soldered on. USD 111 each at Ettus; NI part 782775-01 at Digi-Key (EUR 117.20 with a 4-week lead on the Finnish site) and Farnell (EUR 106.70 ex VAT). Wi-Vi used this exact antenna through real concrete (E3). Kent Electronics (WA5VJB) sells a PCB log-periodic for the same 850 to 6500 MHz band at USD 24 to 39, but its site warns that all orders are much delayed, and I did not confirm that it is the same board as the LP0965.

Comfortable: add two RFspace UWB-2 Vivaldi antennas for the transmit and main receive pair. 600 to 6000 MHz, 10 dBi at 2.4 GHz and 12 dBi at 3.5 GHz, SMA female, 1 kg each, EUR 179 each including VAT at WiMo. Against the LP0965 this adds about 4 to 6 dB per antenna, so 8 to 12 dB on the two-way path, in the upper band where the LibreVNA is weakest. The bigger UWB-1 (430 to 6000 MHz) costs EUR 373.90 and gives 9 dBi at 3.5 GHz, so it buys low-band reach that we do not need. I found no paper using the UWB-2 itself; Vivaldi antennas with a VNA are the common through-wall setup (E4, E7, E9). The four LP0965 then serve as identical receive antennas for the SP4T test.

Risk: a log-periodic antenna radiates each frequency from a different part of the board, so the phase centre moves with frequency. Over a 3.2 GHz sweep this stretches the range response. A short calibration on a metal plate at known distance (as KU Leuven did, E1) removes the fixed part.

Sources:
- Ettus LP0965, https://www.ettus.com/all-products/LP0965/ [search summary; checked 2026-12-12]
- Digi-Key 782775-01, https://www.digikey.fi/en/products/detail/ni/782775-01/16818615 [search summary; checked 2026-12-12]
- Kent Electronics price list, https://wa5vjb.com/Prices-Square.html [search summary; checked 2026-12-12]
- WiMo UWB-2, https://www.wimo.com/en/uwb-2 and UWB-1, https://www.wimo.com/en/uwb-1 [search summary; the page refused a direct fetch; checked 2026-12-12]

### N3. Cables, adapters and calibration

- Four Mini-Circuits FL141-24SM+ (0.6 m, SMA plug both ends, hand-flex, 0.141 in). KU Leuven used five of these with the LibreVNA and counted up to 0.9 dB loss each (E1). About USD 31 each at 25 pieces (aggregator); I did not find a single-piece price. The stiffer 141-24SM+ is USD 23.52 at Digi-Key.
- Moving RF cables change phase, which would corrupt the millimetre phase test. Put the LibreVNA and the antennas on the rail carriage together, so only the USB cable moves.
- Adapters: SMA female-female barrels and right angles. Not priced; I budget an assumed USD 40.
- Calibration: for radar use, KU Leuven calibrated against a reflecting plate in front of the antennas (E1). An SMA open-short-load kit is still useful for checking cables. The reseller "LibreVNA 2.0" package bundles standards, cables and adapters for about EUR 583 more than the plain unit (SDRstore, 12 Oct 2026); buying parts separately is cheaper. Price of a separate kit not checked.

Sources:
- Zenode FL141-24SM+ listing, https://zenode.ai/parts/uhld29rpl5 [search summary; checked 2026-12-12]
- Digi-Key 141-24SM+, https://www.digikey.com.mx/en/products/detail/mini-circuits/141-24SM/16682706 [search summary; checked 2026-12-12]

### N4. Amplifiers for the upper band (comfortable kit)

- LNA: Mini-Circuits ZX60-83LN-S+, 500 MHz to 8 GHz, about 20 dB gain and 1 to 2 dB noise figure as used by KU Leuven. About USD 236 (Octopart); GBP 230.54 including VAT at Digi-Key UK.
- PA: Mini-Circuits ZJL-7G+, 20 MHz to 7 GHz, about 10 dB. USD 198 on a Digi-Key listing (14-week lead).
- Both sit outside the VNA, so they raise the wanted echo above the VNA's fixed internal leakage. The LibreVNA manual says to keep the power into any port below -10 dBm to stay linear. Start with the LNA alone and check the port 2 level with antennas facing the wall before adding the PA.

Sources:
- Octopart ZX60-83LN-S+, https://octopart.com/part/mini-circuits/ZX60-83LN-S+ [search summary; checked 2026-12-12]
- Digi-Key ZJL-7G+, https://www.digikey.com.mx/en/products/detail/mini-circuits/ZJL-7G/25963391 [search summary; checked 2026-12-12]
- LibreVNA user manual, section 3.3, https://raw.githubusercontent.com/jankae/LibreVNA/master/Documentation/UserManual/manual.pdf [read full for that section; checked 2026-12-12]

### N5. RF switch for a small MIMO test (comfortable kit)

- Affordable option: Analog Devices EV1HMC7992LP3D, an SP4T evaluation board for 100 MHz to 6 GHz. EUR 247.30 ex VAT at Digi-Key Germany; CAD 448 at Digi-Key Canada (4 in stock, 10-week lead). It needs two logic lines and a supply, which a Raspberry Pi or Arduino can give. Put it on port 2 behind the LNA and switch between the four LP0965 receive antennas, one sweep per position.
- Turnkey option: Mini-Circuits USB-SP4T-63, 1 to 6000 MHz, absorptive, USB powered and controlled, five SMA. USD 763.58 at Mouser US. It costs more than the VNA, so I left it out of both totals.
- No SP8T board covering 6 GHz turned up at a price I could check.
- Evidence: Cicchetti and colleagues (E4) built their through-wall imager from a VNA, two commercial SP4T switches and a Vivaldi array. I found no radar paper using the HMC7992 board itself.

Sources:
- Digi-Key EV1HMC7992LP3D, https://www.digikey.ca/en/products/detail/analog-devices-inc/EV1HMC7992LP3D/5873010 [search summary; checked 2026-12-12]
- Mini-Circuits USB-SP4T-63 datasheet, https://www.minicircuits.com/pdfs/USB-SP4T-63.pdf, and Mouser price [search summary; checked 2026-12-12]

### N6. Linear rail for the millimetre phase test and synthetic aperture

- VEVOR 1000 mm ball-screw stage, SFU1605 screw, NEMA stepper (model CFJD40-1605-C-1000-FW57). 336.90 at Newegg Canada (currency not stated on the result); an Amazon US VEVOR listing showed USD 269.99 on 21 Jan 2026, but its stroke was not confirmed. A 1605 screw moves 5 mm per turn, so a 200-step motor gives 0.025 mm per full step (modelled). That covers both millimetre steps for the phase test and 1 to 2.5 cm steps for a 1 m synthetic aperture.
- A stepper driver and a controller may not be in the box (not checked). I budget an assumed USD 30.
- Ground truth: the stage's step count is the reference. For the phase test, check it once with a dial gauge or the laser rangefinder named in goldfish_review.md.
- Evidence: MIT Lincoln Lab's teaching radar made SAR images by moving the radar about 5 cm at a time over about 100 inches; a Stanford student build used a 9 ft 80/20 rail (E10). Chen and colleagues moved their VNA and Vivaldi pair over 29 positions along a track (E9).

Sources:
- Newegg VEVOR stage, https://www.newegg.com/p/34F-00KD-00028 [search summary; checked 2026-12-12]
- camelcamelcamel Amazon history, https://camelcamelcamel.com/product/B0G69MSFVQ [search summary; checked 2026-12-12]

### N7. RF absorber for the panel back

- Laird ECCOSORB AN-77: 610 x 610 x 57 mm, rated above 1.2 GHz. USD 333.69 at Digi-Key US, 0 in stock, 1 due on 4 Jan 2027 (read 2026-12-12).
- AN-75 (29 mm) is cheaper at USD 214.20 but is rated only above 2.4 GHz, so it misses the bottom of our band.
- The AN datasheet names shrouding antennas to cut back lobes as a use, with the white face toward the signal. I found no radar paper that names this sheet: unproven for this use.

Sources:
- Digi-Key AN-77, https://www.digikey.com/en/products/detail/laird-technologies-emi/78087099/4360297 [read full via fetch summary; checked 2026-12-12]
- ECCOSORB AN data, https://122.physics.ucdavis.edu/course/cosmology/sites/default/files/files/CMB/Eccosorb.pdf and https://www.acalbfi.com/media/pdf/Cat_ds-eccosorb_foams.pdf [search summary; checked 2026-12-12]

### N8. Tripods

Any camera tripod with a 1/4-20 thread that holds more than 1 kg (the UWB-2 weighs 1 kg). Not priced; assumed USD 30 each. No evidence needed for a stand, so by the rule it is marked unproven.

### N9. Evidence list (each part is tied to these)

- E1. Van Mulders, Vandenbroucke, Mareschal, Cox, Tronquo, Marshall, Lambot, Lievens, De Strycker, "Design and Implementation of an SFCW Radar Platform for Environmental Monitoring", NDT 4(1):6, 2026, doi:10.3390/ndt4010006, https://www.mdpi.com/2813-477X/4/1/6 [read full; checked 2026-12-12]. LibreVNA (software 1.6.2) as a stepped-frequency radar on towers for soil, snow and vegetation, driven from Python 3.11 over TCP on a Raspberry Pi 5. They added a ZJL-7G+ PA (about 10 dB) and a ZX60-83LN-S+ LNA (about 20 dB), used FL141-24SM+ cables and Pasternack horns (PEWAN187-20SF, PEWAN430-20SF). With 2 GHz bandwidth they measured a 0.612 ns pulse against 0.5 ns in theory, a 9.17 cm range resolution. They report S21 dynamic range of 60 dB above 2940 MHz and chose S21 over S12 (55 dB). Limit for us: no wall and no person in this work.
- E2. Gonzalez, Zajdel, Carley (Carnegie Mellon), "Leveraging Inexpensive Lab Tools for Hands-on RF Systems Course", arXiv 2607.23911, 2026, https://www.alphaxiv.org/abs/2607.23911 [read full; checked 2026-12-12]. Ten LibreVNAs at USD 700 each measure S21 between two antennas, with a Python script turning the fixture. Shows routine Python control; it is not a radar.
- E3. Adib and Katabi, "See Through Walls with WiFi!", ACM SIGCOMM 2013, https://www.mit.edu/~fadel/papers/wivi-paper.pdf [read full; checked 2026-12-12]. USRP N210 with SBX boards and LP0965 antennas (6 dBi). Saw moving people behind 8 in concrete walls and 6 in hollow walls; counted 0, 1, 2 and 3 people with 100, 100, 85 and 90 percent accuracy over 80 trials; could not see through concrete thicker than 8 in. Narrowband 2.4 GHz, so it proves the antenna, not our sweep.
- E4. Cicchetti, Pisa, Piuzzi, Pittella, D'Atanasio, Testa, "Numerical and Experimental Comparison Among a New Hybrid FT-MUSIC Technique and Existing Algorithms for Through-the-Wall Radar Imaging", IEEE TMTT 69(7):3372 to 3387, 2021, doi:10.1109/TMTT.2021.3061500 [search summary; the preprint refused a direct fetch; checked 2026-12-12]. VNA, two commercial SP4T switches and a Vivaldi array; a person seen up to 5 m behind a tuff wall.
- E5. Li, Ye, Wang, Yuan, Liu, Fang, Ma, "A Compact Stepped Frequency Continuous Waveform Through-Wall Radar System Based on Dual-Channel Software-Defined Radio", Electronics 14(3):527, 2025, https://www.mdpi.com/2079-9292/14/3/527 [read full via fetch summary; checked 2026-12-12]. 1.00 to 2.27 GHz in 10 MHz steps on an unnamed low-cost SDR; a pipe behind a 28.2 cm wall; a sitting person 1.07 m behind a 17 cm wall at 22.16 dB SNR after SVD-PCA against 15.79 dB for background subtraction.
- E6. Fiske, Huston, Xia (University of Vermont), "Software defined radio based frequency modulated continuous wave ground penetrating radar", SPIE proceedings, COVID-era tests [read full; checked 2026-12-12], https://par.nsf.gov/servlets/purl/10311964. USRP B210 stepped across 800 MHz to 5 GHz in 16 MHz sub-pulses to build a 4 GHz sweep; a stack of soda cans seen at 1.5 m over a 2 m, 50-position scan, but only after per-frequency gain correction. They write that with antennas and room noise "it was nearly impossible to read the results" before that correction.
- E7. Ridhia, Pramudita, Wahyu, Ryanu, "Effect of Barrier Walls on Detection of Breathing Vital Signs with Through-Wall Radar", JNTETI 11(4), Nov 2022, https://journal.ugm.ac.id/v3/JNTETI/article/download/4349/2036 [read full; checked 2026-12-12]. VNA (300 kHz to 8 GHz) with Vivaldi antennas for wall loss; a bladeRF (model not stated) at a single 2 GHz tone saw breathing at 75 and 125 cm behind Hebel brick, with 8.6 and 11.5 dB amplitude loss. Single tone, so it does not prove a stepped sweep on the bladeRF.
- E8. Nuand forum, user "dritory", stepped-frequency radar on a bladeRF 2.0 micro, Jan 2022 and Jan 2025, https://nuand.com/forums/viewtopic.php?p=19492 [read full via fetch summary; checked 2026-12-12]. 100 to 200 frequencies; 5.6 ms per retune when tuning immediately, 0.6 ms with scheduled retunes until the queue fills. No radar result posted.
- E9. Chen, Zeng, Zhong, Gong, Yang, Remote Sensing 16(9):1593, 2024, https://www.mdpi.com/2072-4292/16/9/1593 [read full, recorded in B_motion.md on 2026-12-11]. Lab VNA from 0.1 to 6 GHz, Vivaldi antennas, 12 cm brick and concrete wall, 29 positions; 2.85 cm line-of-sight error.
- E10. MIT Lincoln Laboratory, "Build a Small Radar System Capable of Sensing Range, Doppler, and Synthetic Aperture Radar Imaging" (Charvat, IAP 2011), https://ocw.mit.edu/courses/res-ll-003-build-a-small-radar-system-capable-of-sensing-range-doppler-and-synthetic-aperture-radar-imaging-january-iap-2011/pages/projects, IEEE Spectrum, https://spectrum.ieee.org/coffeecan-radar, and a Stanford build, https://web.stanford.edu/~kimth/www-mit/radar [search summary; checked 2026-12-12].
- E11. Laird ECCOSORB AN product data (see N7) [search summary; checked 2026-12-12].
- Not found: any paper or finished project using a NanoVNA, LiteVNA, SV4401A or SV6301A as a radar through a wall. One student repository plans NanoVNA-H or LiteVNA lake-ice radar with Vivaldis and a gantry, but reports no results yet (https://github.com/jasonkwok475/MECH421-Final-Project [read full via fetch summary; checked 2026-12-12]). These units are unproven for radar.
- Not found: HackRF One radar evidence. It is half duplex ("half-duplex transceiver", https://hackrf.readthedocs.io/en/latest/hackrf_one.html [read full via fetch summary; checked 2026-12-12]), so one board cannot measure S21.

## Kit 2, walking prototype (not yet: do not order now)

Core chips and boards for a 1.6 to 4.8 GHz FMCW chain. Prices are search snapshots and need a fresh check before any order.

| Part | Board | Price (date) | Availability |
|---|---|---|---|
| Ramp synthesiser (not yet) | TI LMX2595EVM, 10 MHz to 20 GHz, can generate frequency ramps | USD 451.70 Arrow; USD 414.32 IChome; EUR 423.89 Digi-Key NL (checked 2026-12-12) | not sold on TI.com and out of stock there; Arrow 12-week lead; Digi-Key NL showed 75 in stock |
| Mixer (not yet) | ADI ADL5802-EVALZ, dual mixer, 100 MHz to 6 GHz | USD 147.47 (Digi-Key BR and MX listings, checked 2026-12-12) | 2 in stock, 10-week lead |
| LNA (not yet) | Mini-Circuits ZX60-83LN-S+ (the same part as the Kit 1 comfortable LNA) | about USD 236 (Octopart, checked 2026-12-12) | in production; Digi-Key CA showed 0 in stock |
| 16-bit ADC (not yet) | TI ADC3660EVM, dual, 0.5 to 65 MS/s | price not found | TI page shows it in stock; one TI guide calls the chip 14-bit, the device table says 16-bit, so check before buying |
| ADC capture (not yet) | TI TSW1400EVM, used by the ADC3660EVM guide | launch price USD 649 in 2012; current price not found | TI now lists the TSW1418EVM as its entry capture card |
| Small FPGA (not yet) | Digilent Arty A7-100T | USD 299 (Digi-Key US, checked 2026-12-12) | in stock at Jameco (3) |
| Compute (not yet) | NVIDIA Jetson Orin Nano Super Developer Kit | USD 249 list (SparkFun); AED 1,333 at desertcart.ae, in stock (checked 2026-12-12) | Besomi UAE shows pre-order, 4 to 5 weeks |

Sources [search summary; checked 2026-12-12]: https://www.ti.com/tool/LMX2595EVM, https://www.arrow.com/en/products/lmx2595evm/texas-instruments, https://www.digikey.com.mx/en/products/detail/analog-devices-inc/ADL5802-EVALZ/2485631, https://www.ti.com/tool/ADC3660EVM, https://www.electronicspecifier.com/boards-and-backplanes/tsw1400evm-ti-industrys-highest-performance-lowest-cost-evaluation-boards, https://www.digikey.com/en/products/detail/digilent-inc/410-319-1/9445912, https://www.sparkfun.com/nvidia-jetson-orin-nano-developer-kit.html, https://www.desertcart.ae/products/524395391-nvidia-jetson-orin-nano-super-developer-kit.md, https://besomi.com/ae_en/dedk0276-nvidia-jetson-orin-nano-super-developer-kit.html

## UAE import and use

One line: TDRA type approval covers equipment with an intentional radio transmitter, Type Approval Policy Version 4 applies from 1 May 2026, TDRA can grant temporary spectrum authorisations of 1 to 90 days, and I found no written exemption for low-power test equipment used in a lab, so ask TDRA in writing before the VNA transmits through a wall.

Sources: TUV, https://tuv.com/ae-ar/market-access-services/market-access-knowledge/uae-telecommunication-apparatus-tdra-approval-21504 [search summary]; Nemko, https://www.nemko.com/blog/updated-regulatory-framework-for-telecom-equipment-in-uae [search summary]; CMS 5G guide (date not shown), https://cms.law/en/int/expert-guides/cms-expert-guide-to-5g-regulation-and-law/united-arab-emirates [search summary]; all checked 2026-12-12. The wall-probing radar power limits (TDRA V4.0 table) are in A_hardware.md section 7. Digi-Key ships to the UAE at USD 75 flat per shipment by DHL, FedEx, UPS or USPS; its page does not say who pays duty (https://www.digikey.com/en/help-support/delivery-information/international-shipping-rates?country=AE [read full via fetch summary; checked 2026-12-12]).
