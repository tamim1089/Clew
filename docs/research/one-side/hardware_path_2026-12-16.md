# Hardware path: what to buy, in which order, and what stops the spending

Date: 2026-12-16. Prices read on 16 Dec 2026 unless a date says otherwise. USD to AED at 3.6725. EUR to USD at 1.08 (early December 2026 range 1.08 to 1.09, search summary, estimate). Nothing was bought, no seller or authority was contacted. Status words: datasheet, measured by others, computed, estimate. "Price not found" means I did not find one.

## First page

**Buy first: Kit A, the bench kit. About USD 1,499 (about AED 5,505).**

- LibreVNA (a 2-port USB network analyser, 100 kHz to 6 GHz), 2 dual-polarisation Vivaldi antennas, 4 stiff cables, 1 low-noise amplifier, tripods and a metal plate.
- Checked prices come to USD 1,168 for the parts plus USD 104 shipping (USD 1,272). I add USD 100 as a placeholder for unpriced small items (labelled assumed) and 10 % for UAE duty and VAT (third-party sources disagree on the duty, so this is an estimate). That gives USD 1,499.
- It proves one thing: that a real block wall, measured at the legal power of 1 microwatt per tone, returns the echo level and the phase slope (7.69 degrees per millimetre at 3.2 GHz, computed) that the simulation says it does.
- Computed echo at legal power: a wall 3 m away returns about -89 dBm (port power -36 dBm, two 6.2 dBi antennas, reflection -7 dB assumed). The LibreVNA floor at 1 kHz IF bandwidth is -85 dBm typical (datasheet-based, computed). So one tone is 4 dB under the floor; 401 tones added coherently give +26 dB. A wall behind a 200 mm block loses another 22 to 30 dB two-way (NIST figures in G_buy_list.md), so the interior wall sits near 0 dB per sweep and needs many sweeps.

**What could go wrong, in numbers:**

1. The LibreVNA cannot walk. 401 points take at least 40.1 ms (10,000 points per second at 50 kHz IF bandwidth, datasheet), so 0.5 m/s at best, with 1 receiver. At 1 kHz IF bandwidth it takes 401 ms, so 0.05 m/s. It is a bench and slow-cart tool only.
2. Above 2.94 GHz its floor is port leakage, 50 dB minimum and 60 dB typical below the stimulus, and a longer averaging time does not lower it (datasheet and manual). That half of the band may not work without the amplifier.
3. The antenna's front-to-back ratio is 8 dB at 1.6 GHz and 12 dB at 4.5 GHz (datasheet plot), not the 30 dB the simulation uses. The house across the street will echo into the back of the antenna. Needs absorber or a shield behind the antenna, and a simulation run at 8 to 12 dB.
4. Antenna efficiency is 45 to 83 % above 1.6 GHz (datasheet). Phase centre of the Vivaldi is not given and moves with frequency.
5. No simulated walking result has been checked on real hardware. Nothing in the plan is measured yet.

**What would stop the spending** (after Kit A, each is one afternoon):

- Measured wall echo level differs from the Sionna twin by more than 6 dB. This is the project's own stop rule (HARDWARE_SPEC.md). Stop and recompute every number.
- Phase slope on the wall differs from 7.69 degrees per millimetre at 3.2 GHz by more than 10 % over 20 steps of 1 mm.
- After subtracting 100 sweeps, the leftover above 2.94 GHz is not at least 13 dB under the predicted wall echo, even with the amplifier. Then drop the LibreVNA for the upper band and test the bladeRF (USD 540).
- Front-to-back measured on the bench is under 8 dB, or a plate placed behind the antenna at 3 m changes the echo by more than 3 dB. Then the antenna needs a back shield before anything else is bought.

## 1. Which radio can do this while a person walks?

The rule: the antenna moves less than 2 cm per sweep of one transmitter, so top speed = 0.02 m / sweep time. The simulation asks for 401 tones in 10 ms or less and at least 4 receive channels at the same time. **No radio I could buy for under USD 1,000 does that.** The closest ones walk slowly with 1 or 2 receivers.

| Radio | Band | Sweep time for 401 tones (sum shown) | Dynamic range | Channels | Price (date, seller) | Ships to UAE | Raw data | Max walking speed | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| LibreVNA | 100 kHz to 6 GHz (datasheet) | 401 / 10,000 per s = 40.1 ms at 50 kHz IF bandwidth; 401 ms at 1 kHz (computed) | S21 at 10 Hz IFBW, 0 dBm: 85 min / 105 typ below 2.94 GHz; 50 min / 60 typ above (datasheet, preliminary) | 1 TX, 1 RX | EUR 379.91 ex VAT, in stock, eleshop.eu (16 Dec, page saved by the owner); USD 650 HamGeek (not reopened, page returned 429) | Not stated on the page | Yes, SCPI over TCP | 0.5 m/s at 50 kHz, 0.05 m/s at 1 kHz | Fails walking. Passes bench and slow cart. |
| LibreVNA + 4-way switch | same | 4 x 40.1 = 160.4 ms (computed) | same | 4 RX in turn | switch EUR 247.30 ex VAT (12 Dec, not reopened) | not found | yes | 0.125 m/s | Fails walking. |
| bladeRF 2.0 micro xA4 | 47 MHz to 6 GHz, 56 MHz at a time (Nuand) | 64 hops x 0.6 ms scheduled retune = 38.4 ms; 64 x 5.6 ms = 358 ms if not scheduled (retune times from one forum user, measured by others; queue limit 16) | not published; +8 dBm CW out; chip NF 2 to 3.8 dB (AD9361 datasheet excerpts) | 2 TX, 2 RX | USD 540.00, in stock, ships in 1 to 2 days, Nuand (16 Dec) | page does not say | yes (libbladeRF) | 0.52 m/s scheduled, 0.056 m/s not | Walks slowly. You write the sweep. Random LO phase after every retune, so one RX must be a reference. |
| USRP B210 | 70 MHz to 6 GHz, 56 MHz (Ettus) | same chip, retune not found; chip fast-lock 15 to 25 us x 64 = 1.6 ms is a lower bound only | not published | 2 TX, 2 RX | USD 2,483.00, Ettus (16 Dec; 2,387 seen earlier in search summary) | not found | yes (UHD) | not found | Same limits as the bladeRF at 4.6 times the price. Not worth it. |
| LimeSDR Mini 2.0 | 10 MHz to 3.5 GHz, 40 MHz, 12 bit, 1 TX 1 RX (Lime page) | not computed | not published | 1 TX, 1 RX | USD 502 RigPix Jan 2026 (search summary) | not found | yes | not computed | Fails: stops at 3.5 GHz, so 1.6 to 3.5 GHz only (7.9 cm range cell instead of 4.7 cm). LimeSDR USB 3.8 GHz, discontinued. |
| Novelda X4 / XeThru | centre 7.29 or 8.748 GHz (search summaries) | n/a | n/a | n/a | price not found | not found | yes | n/a | Fails: wrong band. |
| Walabot Developer (Vayyar) | 3.3 to 10 GHz US model, 6.3 to 8 GHz EU model (tech brief, read) | frame rate not found | not found | 18 antennas, raw data on the Developer | USD 599.95 sold out on walabot.com; retired at SparkFun and Core Electronics | not found | yes | not found | Fails: no 1.6 to 3.3 GHz, retired, power not adjustable to 1 uW. |
| Time Domain / Humatics P440 | 3.1 to 4.8 GHz pulses (trade press, 2015 draft manual) | pulse radio, not stepped | 30 / 42 / 48 dB at integration 1 / 16 / 64 | 1 | price not found; availability not found | not found | via API | not found | Fails: covers 1.7 GHz of the 3.2 GHz band, about 50 uW transmit. |
| ILMsens m:explore | not confirmed; one paper on their chip says 6 to 8.5 GHz | n/a | n/a | n/a | price not found | not found | n/a | n/a | Product page not reached, so I cannot rate it until the band is confirmed. |
| Own build: LMX2595 synthesiser + mixers + multi-channel ADC | 10 MHz to 20 GHz, VCO 7.5 to 15 GHz (TI datasheet) | stepped: 401 x (20 us calibration + 5 us dwell) = 10.0 ms (computed); chirp 1 ms (MIT used 1 ms) | ADC3660 SNR 81.9 dBFS (audit 05) | as many as you build | LMX2595EVM USD 513.21 Mouser (0 in stock, 12 weeks, search summary); GBP 402.61 ex VAT Digi-Key UK (search summary); ADC board price not found | Digi-Key yes, USD 75 per shipment | yes | 2.0 m/s stepped | Only route to 10 ms. It cannot sweep 1.6 to 4.8 GHz in one ramp (audit 05-B004). Months of work, not a purchase. |
| Switched antennas on a VNA | as the VNA | switch adds 40.1 ms per receiver | | | | | | | Does not fix speed. |
| Lab VNA (Keysight, R&S, Copper Mountain) | to 6 GHz and up | likely under 10 ms | high | 2 | price not found | not found | yes | not found | Not searched further. Price class far above the others (estimate). |

**What the LibreVNA is still good for:** the bench wall test, the polarisation and antenna-delay calibration, and a slow cart or rail scan. A rail scan stops at each position, so sweep time does not matter. A cart rolling at 0.25 m/s moves 1 cm per 40 ms sweep.

**Where the other AI's review (docs/structural-imaging-purchase-review.md) stands.** I checked it. Its Bosch prices are right (GLM 20 AED 220, GLM 40 AED 375 on shop.misar.ae today). Its simulation results (zero interior walls from a fixed spot) are its own runs and I did not repeat them; they do not apply to a walking mast. Its advice to borrow an instrument is weaker than buying: a LibreVNA costs EUR 380 ex VAT. It does not discuss legal power or sweep time, so it does not say which radio can walk.

## 2. Three kits

Totals are cumulative, in USD and AED, with 10 % duty and VAT estimate. Unpriced items are listed so you can add them.

**Kit A, bench, one wall: about USD 1,499 (AED 5,505).** Checked parts:

| Item | Price | Date and seller |
|---|---|---|
| LibreVNA (cables and open-short-load kit included) | EUR 379.91 ex VAT = USD 410.30 | 16 Dec, eleshop.eu |
| 2 x Sevskiy AN220203-02A dual-pol Vivaldi | USD 198.98 each = 397.96, 96 in stock, ships in about 11 days from Germany, plus USD 29 flat marketplace shipping | 16 Dec, Digi-Key US |
| 4 x Mini-Circuits FL141-24SM+ cable | about USD 31 each = 124 (25-piece price, single price not found) | 12 Dec, not reopened |
| 1 x Mini-Circuits ZX60-83LN-S+ amplifier | about USD 236 | 12 Dec; Octopart returned 403 today |
| Digi-Key shipping to the UAE | USD 75 per shipment (DHL, FedEx, UPS, USPS) | 16 Dec |
| Placeholder for tripods, adapters, plate | USD 100, **assumed, not a price** | |
| Duty and VAT | 10 %, estimate | |

Not priced: metal plate, precision mover, eleshop shipping to the UAE. Optional: LibreCAL calibration box EUR 136.32 ex VAT (eleshop, search summary).

**Kit B, rail or cart on the pavement, one real villa side slowly: about USD 2,021 (AED 7,421).** Kit A plus a 1 m VEVOR ball-screw stage (USD 269.99 on Amazon US, 21 Jan 2026, not reopened) and two Bosch GLM 40 laser meters (AED 375 each, 16 Dec, Misar; one for distance along the wall, one to the garden wall). Not priced: cart or trolley, height-adjustable mast (target 2.6 to 3.0 m, changeable), absorber for the antenna back. Scan the row pair in two passes at two heights. Laser readings give mm-level ground truth of position for the test.

**Kit C, walking prototype at or under 0.5 m/s: about USD 6,162 (AED 22,631).** Kit B plus 2 bladeRF 2.0 micro xA4 (USD 540 each, Nuand), 4 more Sevskiy, 4 more ZX60-83LN-S+ amplifiers (USD 944; the PMA3-83LN+ chip is about USD 19.53 at Digi-Key but its board price was not found), 2 SparkFun GPS-RTK2 boards (USD 259.95 each, in stock, 16 Dec) and one OAK-D Pro camera (USD 399 to 429, Luxonis, search summary). Not priced: RTK antennas, pole, battery, enclosure. Two-board clock sync is **not verified**. If it fails, one board gives 2 receivers.

**Stop rules.** Kit A gates are on the first page. Kit B: stop if the real wall coverage is under 50 % (the simulation says 0.75, HARDWARE_SPEC.md), or ghosts are above 15 % (twice the simulated 7 to 8 %), or laser and tape differ by more than 1 cm. Kit C: stop if the measured retune per hop is above 0.6 ms with queue refill. Then 64 hops take 358 ms, 0.056 m/s, and the only way to 10 ms is the own build above.

## 3. Antennas

| Antenna | Band | Pol | Weight | Price | Notes |
|---|---|---|---|---|---|
| Sevskiy AN220203-02A (recommended) | 650 to 9000 MHz | two orthogonal linear, 2 SMA | 150 g, 180.6 mm cube (datasheet) | USD 198.98, Digi-Key, 16 Dec | Gain 6.2 to about 7.7 dBi over 1.6 to 4.8 GHz, efficiency 45 to 83 %, return loss -9 dB or better, **front-to-back 8 to 23 dB** (8 at 1.6 GHz, 12 at 4.5 GHz), port-to-port decoupling about -30 to -50 dB (all read by eye from the datasheet plots). Phase centre not given. |
| Ettus LP0965 | 850 MHz to 6.5 GHz | not stated | not stated | USD 116.00, Ettus, 16 Dec | Log-periodic: phase centre moves with frequency by design. Two needed for two polarisations. |
| RFspace UWB-2 | 600 to 6000 MHz | single | 1 kg | EUR 179 incl. VAT (12 Dec) | wimo.com returned 403 today. Too heavy for a pole. |

The Sevskiy is light enough for a pole and gives both polarisations from one body. Its weak points are the front-to-back ratio and the phase centre. A cheap fix for both is absorber or a metal shield behind it, then measure on the bench. Horn and ridged-horn antennas have steadier phase centres but I found no light, priced, dual-pol horn for this band.

## 4. Position while walking

The need: 1 cm rms and sideways drift under 0.1 %. Along-street drift costs nothing (HARDWARE_SPEC.md).

| Method | Accuracy and source | Cost | Meets 0.1 % sideways? |
|---|---|---|---|
| Laser meter aimed at the garden wall | Bosch GLM 50 C: +-1.5 mm good conditions, +-3.0 mm poor, 0.15 mm/m extra (Bosch technical data, datasheet) | AED 375 (GLM 40, Misar) | Yes, no drift, if the wall is straight |
| Wheel on the ground | 0.20 % best case with wheel plus gyro on a road benchmark; slip is the main error (arXiv 2505.04438, measured by others) | price not found | Not for sideways. Fine along the street. |
| Phone or camera tracking | Final drift over 84 to 514 m: ARKit 0.06 to 0.54 %, T265 0.73 to 2.0 %, ZED 2 1.0 to 5.5 % and 206 m on 514 m outdoors (Kim et al. 2022, arXiv 2207.06780, measured by others) | OAK-D Pro USD 399 to 429; ZED 2i USD 499 | No. 20 m gives 1 to 11 cm with the best system. |
| Intel T265 | Discontinued, last order 28 Feb 2022 (Intel PCN807360). Intel claims 1 % closed loop; a robot-arm test saw up to 10 cm error during acceleration | used only | No |
| RTK GNSS (ZED-F9P) | 0.01 m + 1 ppm (datasheet); urban test 10 to 30 mm (PMC10007599) | USD 259.95 per board, two needed, antennas not priced | Probably. Not measured beside a two-storey wall. Needs a base or a correction service (not checked). |
| Wall echo phase of the radar | sub-millimetre, in the simulation already | free | Yes where a wall echo exists |

Cheapest route: laser to the garden wall for sideways, wheel or camera for along the street, radar wall echo as the fine ruler. Test it against tape marks on a 20 m walk in Kit B.

## 5. Calibration, cheapest way

| Error | Why it matters | Cheapest fix | Cost |
|---|---|---|---|
| Gain and phase of each cable and channel | 1 degree of phase is 0.13 mm at 3.2 GHz | Open-short-load kit that comes with the LibreVNA; LibreCAL later | 0 (optional EUR 136.32) |
| Antenna delay and phase centre | moves with frequency, up to a range cell (4.7 cm) | Metal plate at 1.000 m (laser-measured), fit delay against frequency | plate: price not found |
| H and V balance | audit 13: a 0.36 degree or 0.055 dB error leaks the facade into the corner channel at -50 dB | Flat plate gives HH = VV; rotated dihedral gives HH = -VV | same plate |
| Leakage | changes with the body and cables | Subtract inside the first 1 m of path each frame | 0 |
| Cable flex and heat | few degrees, cannot be avoided (Gore, search summary) | Keep the VNA on the carriage; re-measure the plate every 10 minutes | 0 |

## 6. Law (TDRA, UAE)

Source: TDRA, Regulations Ultra-Wide Band and Short Range Devices, Version 5.0, 30 October 2023. I read the full text: https://tdra.gov.ae/-/media/About/regulations-and-ruling/EN/UWB-and-SRD-Regulations-50.ashx

- Clause 4.5: "UWB devices for Ground Penetration Radars (GPR) / Wall Penetration Radars (WPR) imaging systems shall comply with the most recent version of EN 302 066."
- 4.5.1: mean e.i.r.p. density at most -51.3 dBm/MHz for 1600 to 3400 MHz and -41.3 dBm/MHz for 3400 to 5000 MHz, and "a maximum mean e.i.r.p. density of -75 dBm/kHz applies in the RNSS bands 1164-1215 MHz and 1559-1610 MHz in case of spectral lines".
- 4.5.2: peak "> 1000 to 18000 -30dBm/MHz (e.i.r.p.)" and "The method of measurements is given by EN 302 066."
- Article 3.2: "The usage is allowed under Class Authorization" and "on a non-interference and non-protection basis."
- Article 3.3: "If the usage ... exceeds the permitted technical conditions ... the application can be submitted as part of other related UAE Spectrum Regulations (e.g. Fixed Radio Systems, Private Mobile Radio (PMR) Service, and Unmanned Aircraft Radio Systems (UAS etc.) as appropriate."

This is the same table as Version 4.0, so the project's 1 microwatt per tone stands. I found no police or government exemption in the text (searched for government, police, security, military, exempt). The limits are for "undesired emissions", and ETSI EN 302 066 expects the device within 1 m of the wall (quoted in power_budget_2026-12-14.md, not re-read by me). Scanning from 3 m has no stated footing. Whether the bench kit needs an import or type-approval step: I found no TDRA page that says. Ask in writing before transmitting through a wall (not done).

## 7. Simulator numbers

All numbers, with status and source, are in `results/oneside/hardware_errors.json`. Keys without a prefix are the LibreVNA kit (A and B); `walk_` keys are the bladeRF kit (C). Short form for kit A and B: position 0.003 m rms (estimate), drift 0.0005 (estimate; 0.0054 if only a camera is used, measured by others), gain 0.1 dB, phase 0.1 degree, noise figure 39 dB (computed, simulator uses 6), leakage after subtraction -40 dB (estimate), sweep 40.1 ms, 1 receive channel, polarisation imbalance 0.5 dB and 5 degrees (estimate), **front-to-back 8 dB worst case (datasheet plot), simulator uses 30 dB**. Most of these are estimates until Kit A measures them.

## Checks and blocked links

- Reopened on 16 Dec: LibreVNA (owner-saved eleshop page), bladeRF (Nuand), Sevskiy (Digi-Key), B210 (Ettus), SparkFun RTK2. Totals recomputed in a script. The JSON parses.
- Not reopened: the ZX60-83LN-S+ amplifier (Octopart 403) and the VEVOR stage (not tried). Their prices are from 12 Dec and 21 Jan.
- Blocked or failed links are listed in /home/hex/Clew/LINKS_FOR_YOU.md.

## STOPPED

- hgeek.com LibreVNA page: HTTP 429, price not confirmed.
- eleshop.eu page: 403 to my fetch; the owner's saved copy was used.
- wimo.com UWB-2 page: 403, price and weight not confirmed.
- octopart.com ZX60-83LN-S+: 403, price from 12 Dec only.
- SparkFun URL I guessed: 404, my mistake; the right page opened later. Logged and corrected.
- Not done for lack of time: ILMsens band and price, Humatics availability, USRP retune time, LimeSDR retune time, HMC7992 switch speed, TDRA type-approval page, cart, mast, plate and wheel prices, UAE shipping from eleshop, two-board bladeRF sync, EUR/USD exact rate, UAE duty on electronics (sources disagree).
