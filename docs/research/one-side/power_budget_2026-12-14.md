# Power budget: is 1 uW per tone legal, and how to get up to 20 dB more

Date checked: 2026-12-14. Nothing in the code was edited.

Labels: SOURCE = read in a document I opened. MODELLED = my arithmetic from SOURCE numbers and the simulator constants. ESTIMATE = engineering judgement, not computed from a source and not tested.
Document status: [full text] = I read the whole clause or section myself. [summary only] = I saw a web summary, not the text.

## Findings

1. For the stepped-frequency sweep in `sim/oneside.py`, the TDRA V4.0 table gives exactly 1 uW EIRP per tone (-30 dBm in 1 MHz, peak). The mean limit is looser than that for this sweep (4.7 dB spare at 1.6 to 3.4 GHz, 14.7 dB spare at 3.4 to 4.8 GHz), so the peak limit sets the tone power. MODELLED.
2. V4.0 is not the current TDRA edition. Decision 35/2023 (30 Oct 2023) adopted a fifth version and repealed the V4.0 adoption. I could not find the V5 text, so every number below comes from a replaced edition. SOURCE for the decision [summary only].
3. The V4.0 limits are written for "undesired emissions" of a radar used within 1 m of the wall. Clew scans from 3 m. The 1 uW figure has no confirmed legal footing for that geometry until TDRA answers in writing (audit E19).
4. V4.0 has no police or government rule for wall radar. I found no written exemption route in any document I opened.
5. The recoverable 20 dB comes mostly from time and front-end noise, not from transmit power. The one legal change that adds transmit-side signal is a chirp (FMCW) measured under the peak rule, about +11 dB, and it needs a TDRA answer on how a chirp is measured.

## Question 1. What TDRA, FCC and ETSI allow

### TDRA, "Regulations for Ultra-Wide Band and Short Range Devices", Version 4.0, document date 21 December 2020 [full text]
Source: https://ib-lenhardt.com/assets/pdf/archive/UWB_and_SRD_Regs_V4.0.pdf (a copy of the TRA/TDRA PDF; I extracted the text with pdftotext). SOURCE.

- Clause 4.5 (page 19 of 20): "UWB devices for Ground Penetration Radars (GPR) / Wall Penetration Radars (WPR) imaging systems shall comply with EN 302 066."
- Clause 4.5.1: "The values of mean power density of undesired emissions shall not exceed the values as given in the following table", maximum mean e.i.r.p. density:

| Frequency (MHz) | dBm/MHz |
|---|---|
| < 230 | -65 |
| 230-1000 | -60 |
| 1000-1600 | -65 (note 1) |
| 1600-3400 | -51.3 |
| 3400-5000 | -41.3 |
| 5000-6000 | -51.3 |
| > 6000 | -65 |

  Note 1: "-75 dBm/kHz applies in the RNSS bands 1164-1215 MHz and 1559-1610 MHz in case of spectral lines in these bands."
- Clause 4.5.2: peak power density of undesired emissions, "> 1000 to 18000: -30 dBm/MHz (e.i.r.p.)". "The method of measurements is given by EN 302 066."
- Special rule for police or government users: none. A search of the extracted text for government, police, security, military, exempt found nothing relevant to clause 4.5.
- Averaging time: not stated in TDRA V4.0. It defers to EN 302 066 (below).

### TDRA Decision 35/2023 [summary only]
https://www.lexismiddleeast.com/law/UnitedArabEmirates/AdministrativeDecision_35_2023/en : "On the Adoption of the Fifth Version of the Regulation for Ultra-Wideband (UWB) and Short-Range Devices (SRD)", issued 30 October 2023; it abrogates Decision 55/2020 of 21 December 2020, which adopted the Fourth Version. I did not find the V5 PDF on tdra.gov.ae (the regulations page I tried returned 404). The UAE Telecom Law text (government-entity definitions, any state-user carve-out) returned 403 or 404 from all three hosts I tried, so I did not read it.

### ETSI EN 302 066 V2.2.1 (2020-06) [full text of the clauses below]
Source: https://www.etsi.org/deliver/etsi_en/302000_302099/302066/02.02.01_60/en_302066v020201p.pdf . SOURCE.

- Introduction: GPR/WPR are "designed to operate while in contact with, or in close proximity to the ground or the wall, and their emissions are directed into the ground or wall". The limits apply to "undesired emissions": those "radiated in all directions above the ground ... including ... emissions reflected or passing through the media under inspection".
- Clause 4.3.2 and 4.3.3: "There is no regulatory limit for the UWB maximum mean power spectral density" and "...maximum peak power in the main lobe of the GPR/WPR antenna (towards ground or wall)".
- Clause 4.3.4.3, Table 2 (peak): "> 1 000 to 18 000: -30 dBm/MHz (e.i.r.p.)". Peak measured per clause 6.2.5: positive peak detector, "RBW to no less than 1 MHz".
- Annex C, Table C.1 (mean, dBm/MHz EIRP): 1600-3400 -51.3; 3400-5000 -41.3; same numbers as TDRA 4.5.1.
- Annex C, formulas for stepped-frequency systems: Power_mean = Power_peak + conversion_factor (C.3), conversion_factor = 10 log(DT/ST) (C.4). DT is the dwell time and ST the scan time, "measured ... in zero-span mode ... using 1 MHz resolution bandwidth". ST is the interval between each time the transmitter hops back to the first frequency. Formulas exist only for pulses (C.1, C.2) and stepped frequency (C.3, C.4); none for a chirp.
- Annex B (deactivation): the transmitter must switch off within 10 s of the operator releasing a non-locking switch, and the equipment shall be "designed to operate while in contact with, or in close proximity, or within one metre of, to the ground or the wall".
- Averaging time: ETSI uses a duty ratio DT/ST, not a fixed time window.

### FCC 47 CFR Part 15 Subpart F [full text, eCFR API, version dated 2026-12-01]
Links: https://www.ecfr.gov/current/title-47/part-15/subpart-F/section-15.509 , .../section-15.510 , .../section-15.511 , .../section-15.521 . SOURCE. (The Cornell page summary garbled the 15.510 table; I used the eCFR text.)

- 15.509 (GPR and wall imaging, law enforcement, fire fighting, rescue, research, mining, construction; Part 90 eligibility): average EIRP, 1 MHz RBW: 960-1610 -65.3; 1610-1990 -53.3; 1990-3100 -51.3; 3100-10600 -41.3 dBm. Peak 0 dBm EIRP in 50 MHz around the highest emission (paragraph f). Hand-held units need a switch that stops transmission within 10 s.
- 15.510 (through-wall imaging, only law enforcement, emergency rescue, firefighting under state or local government; Part 90 Public Safety Radio Pool licence): for fC and fM between 1990 and 10600 MHz, average EIRP 960-1610 -46.3; 1610-10600 -41.3 dBm per MHz; 1559-1610 MHz -56.3 dBm per kHz; peak 0 dBm EIRP in 50 MHz. The UWB class below 960 MHz is separate.
- 15.511 (fixed surveillance systems): 960-1610 -53.3; 1610-1990 -51.3; 1990-10600 -41.3 dBm per MHz; peak 0 dBm in 50 MHz. Not a walking device.
- 15.521: above 960 MHz the average limits are "RMS average measurements over a 1 MHz resolution bandwidth ... an RMS detector, and a 1 millisecond or less averaging time".

### Side by side

| Item | TDRA V4.0 (via EN 302 066) | FCC 15.510 (through-wall, police) |
|---|---|---|
| Mean, 1.6 to 3.4 GHz | -51.3 dBm/MHz | -41.3 dBm/MHz (1610 up); band must be inside 1990-10600 MHz |
| Mean, 3.4 to 5 GHz | -41.3 dBm/MHz | -41.3 dBm/MHz |
| Peak | -30 dBm per 1 MHz (RBW at least 1 MHz) | 0 dBm per 50 MHz |
| Averaging | duty ratio DT/ST, 1 MHz RBW zero-span | 1 ms or less, RMS, 1 MHz RBW |
| Who | any class-authorised user; no police rule found | law enforcement and rescue only, Part 90 licence |
| Distance | within 1 m of the wall (ETSI Annex B) | not stated in the text I read |

## Question 2. From limits to power per tone

Sweep constants: `sim/walk.py` line 22: 401 tones from 1.6 to 4.8 GHz, 8 MHz steps. `sim/oneside.py` line 32: `PAIR_S_PER_M = 128 / 8 / 1.2` = 13.33 pair-seconds per metre. Line 31: `P_INST = 1e-6` W. Line 66: noise variance = kT F / (t_tone P_INST G_RX), so SNR is proportional to P times dwell. All MODELLED unless marked.

Real-device timing from those constants:
- 16 receivers in parallel give 16 pair-seconds per second of walking, so Tx count does not matter, only parallel Rx count does. 1.2 m/s gives 13.33 pair-s per metre.
- Each of the 128 pairs gets 0.833 s / 8 = 0.104 s per metre; per tone 0.104 / 401 = 260 us per metre of walk.
- A frame must finish every lambda/4 at 4.8 GHz = 1.56 cm, which is 13 ms at 1.2 m/s. 8 Tx x 401 tones = 3208 dwells give 4.05 us per dwell (this matches audit 04-B010).

Peak rule: a single tone sits in one 1 MHz bin, so its peak power in 1 MHz is the tone power, and TDRA 4.5.2 gives -30 dBm/MHz EIRP, so tone power at most -30 dBm = 1.0 uW.

Mean rule with one Tx on at a time and uniform dwell: DT/ST = 1/401 gives 10 log(1/401) = -26.03 dB.
- Mean = -30 - 26.03 = -56.03 dBm/MHz.
- Spare against -51.3 (1.6-3.4 GHz): 4.7 dB. Spare against -41.3 (3.4-5 GHz): 14.7 dB.
- Tone power allowed by the mean rule alone: -25.3 dBm = 3.0 uW (low band), -15.3 dBm = 29.7 uW (high band).
- Both rules together: the lower of the two, so peak -30 dBm = 1 uW binds in both bands.

Verdict on `P_INST = 1e-6`: it equals the V4.0 peak limit for one tone, so it is neither too strict nor too loose for that reading. It is right only if (a) TDRA applies the V4.0 table to a wanted signal and (b) V5 left the numbers unchanged and (c) the 3 m stand-off is accepted. None of the three is confirmed.

Three flaws in the sim's budget that go the other way (all from audit 04, not re-checked by me beyond the arithmetic):
- Tones at 1600 and 1608 MHz are inside the 1559-1610 MHz RNSS band, where spectral lines are limited to -75 dBm/kHz. A 1 uW tone is -30 dBm in 1 kHz; at 1/401 duty the mean is -56 dBm/kHz, which is 19 dB over (MODELLED).
- If 8 Tx transmit on the same tone in a row (tone-major order), duty is 8/401, mean -47.0 dBm/MHz, 4.3 dB over -51.3. Use Tx-major order (MODELLED).
- A stepped synthesiser with 20 us settling per 4 us dwell loses 7.8 dB of useful time (audit 04-B010, MODELLED). The sim assumes zero dead time, so its SNR is optimistic for stepped hardware.

## Question 3. Levers inside or near the limit

Because noise variance scales as 1 / (P x dwell x G), gains from independent levers add in dB. They have not been run in the simulator; the plan's `NOISE_DB` input is the quick check (NOISE_DB = -10 is +10 dB, -20 is +20 dB).

| Lever | dB gained | Cost | Legal status | Label |
|---|---|---|---|---|
| Low-noise amplifier in front of each receiver, noise figure 6 dB to 3 dB | +3.0 | cheap parts; `NF_DB = 6.0` in the sim is "assumed" | none needed | ESTIMATE (audit 04-B020 puts a first-stage LNA array near 2 to 3 dB) |
| Receivers in parallel 16 to 32 (to 64) | +3.0 (+6.0) | 2x (4x) receive chains; Tx count irrelevant | none | MODELLED, 10 log(32/16) |
| Slower walk 1.2 to 0.6 m/s (0.3, 0.24) | +3.0 (+6.0, +7.0) | 35 s (70 s, 88 s) per 21 m row instead of 17.5 s | none | MODELLED, 10 log(1.2/v) |
| Stop and stare at chosen spot, 10 s (25, 60, 100, 250) vs walking 3 m | +6.0 (+10.0, +13.8, +16.0, +20.0) | seconds on site per spot; loses the synthetic aperture along x, so cross-range at that spot is the 45 cm panel only | none | MODELLED, 10 log(16 T / 40 pair-s); image quality ESTIMATE |
| Two Tx on at once, on different tones | +3.0 | second tone path in each receiver, more complex mixer | needs a TDRA or test-house ruling; duty 2/401 gives mean -53.0 dBm/MHz, 1.7 dB under the low-band limit (3 Tx: 0.04 dB under, too tight) | MODELLED arithmetic, legal reading ESTIMATE |
| Eight Tx on at once above 3.4 GHz only | +9.0 on those tones | 8 tones at once in each receiver; band is 3.4-4.8 GHz only; 10.7 cm range resolution; more wall loss at the higher tones (not computed) | duty 8/401 gives -47.0 dBm/MHz, 5.7 dB under -41.3; same ruling needed | MODELLED arithmetic, legal reading ESTIMATE |
| Chirp (FMCW) instead of stepped tones | +11 | already the plan in `A_hardware.md`; also removes the 7.8 dB dead-time risk | needs TDRA answer on how a chirp is measured; EN 302 066 has no chirp formula | MODELLED, see below |
| FCC-style police class (-41.3 mean from 1610 MHz, 1 ms RMS, 0 dBm peak per 50 MHz) | up to +12.6 (tone up to 18 uW) | an authorisation that does not exist in UAE texts I read | none found; this is a request, not a right | ESTIMATE, from 15.521 averaging with 4.05 us dwell: -41.3 + 23.9 = -17.4 dBm |
| Fewer tones (401 to 201) | 0 | shorter unambiguous range (37.5 m to 18.75 m), so deep-room echoes fold | none | MODELLED |
| Narrower band | 0 (range resolution worse) | resolution 4.7 cm to 10.7 cm for 3.4-4.8 GHz | none | MODELLED |
| Police or government exemption | not quantifiable | no exemption text found in V4.0, not found in any document I opened | open question for TDRA | no evidence |

Why fewer tones and a narrower band give 0 dB: with total time fixed, each tone gets T/N, so per-tone noise variance goes as N/T; the coherent sum over N tones multiplies SNR by N, giving a total proportional to T and independent of N. The same holds for any band. They help only when they release headroom under the mean rule, as in the 8-Tx row above.

Chirp arithmetic (MODELLED). I passed a linear chirp at 3.2 GHz per 100 us (3.2e13 Hz/s) through a Gaussian filter of 1 MHz bandwidth and compared the peak to a tone of the same power: -11.5 dB. So the -30 dBm/MHz peak limit allows a chirp with total power near -18.5 dBm (14 uW). The mean limit gives the same size: -51.3 dBm/MHz + 10 log(1800 MHz) = -18.7 dBm (13 uW, the same figure as `A_hardware.md`). Against 1 uW per tone, that is +11 dB. The filter shape and the real analyser behaviour are assumed, so treat +11 dB as plus or minus several dB. Audit 05-B009 claims about 23 dB; I did not reproduce that number.

Why more Tx does not help: pair-seconds per second equals the number of parallel Rx (N_tx x N_rx pairs, each with 1/N_tx of the time). So `PAIR_S_PER_M` depends only on the Rx count and the speed.

### Cheapest combinations

| Target | Combination | Total | Cost |
|---|---|---|---|
| +10 dB, no legal question | LNA front end (+3.0) and walk at 0.24 m/s (+7.0) | +10.0 | 88 s per 21 m row, cheap LNAs; ESTIMATE on the +3.0 |
| +10 dB, one legal question | FMCW chirp (+11) alone | +11 | TDRA must accept the chirp measurement; no walk-time cost |
| +20 dB, no legal question | LNA (+3.0), 32 receivers (+3.0), 60 s stare at each deep-room spot (+13.8) | +19.8 | 16 more receive chains; 60 s per spot, 3 spots is 3 min; no aperture along x at the stop |
| +20 dB, with legal question | FMCW (+11.5), LNA (+3.0), 32 receivers (+3.0), walk 0.6 m/s (+3.0) | +20.5 | TDRA chirp ruling; 35 s per row; 16 more receive chains |

Check against the earlier note (`levers_2026-12-12.md`, T6): +20 dB there means 100 uW EIRP per tone, which is 20 dB over the V4.0 peak limit. This table reaches +20 dB with signal-to-noise levers that leave transmit power at 1 uW per tone (rows 3 and 4 differ only in how the chirp ruling is used). The stare route changes the image geometry, so T6 must be re-run on that geometry; it is not covered by the existing result.

## Open items (in order of value)

1. Get TDRA V5 and diff clause 4.5 against V4.0 (audit 04-L2).
2. Ask TDRA in writing (audit E19): the 3 m stand-off, whether the table is an operating limit for air-coupled imaging, how a chirp and simultaneous Tx are measured, and whether a state-user authorisation exists.
3. Run the simulator at NOISE_DB = -10 and -20 with the stare geometry, since the stare route loses aperture.

## Limits of this note
- V5 not read; telecom-law text not read; Lexis decision page read as a summary.
- All dB figures for levers are arithmetic on source numbers, not simulator output.
- The chirp factor uses a Gaussian 1 MHz filter, not a measured spectrum analyser.
