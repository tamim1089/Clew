# Hard villa numbers with sources (2026-12-16)

Numbers are in results/oneside/hard_villa_numbers.json. This file says where each one came from and how well I checked it. Labels: read in full, read in part, summary only (a search result or a page summary, text not seen), none. Status: source (a number I read) or estimate (my judgement, no source).

## Three findings that could change the hardware choice

1. The edge beam is at antenna height. A Gulf villa is a concrete frame with block infill, and the beam under the first-floor slab runs along the whole facade. I found no UAE drawing, so the depth is an estimate. Likely beam depth is 0.5 m (range 0.3 to 0.7 m) from slab top to underside. With a 3.5 m floor-to-floor height and 0.1 m of floor finish, the underside is 2.9 m above the floor (range 2.5 to 3.5 m for floors of 3.2 to 4.0 m). The concrete band then runs from about 2.9 to 3.4 m, and the antennas at 3.0 m and 3.4 m sit inside it. Calculation: underside = floor-to-floor minus 0.10 minus beam depth. The 3.0 m row is level with the beam for floor heights up to 3.6 m (depth 0.5 m). Rows at 2.2 m or lower are below the beam in every case I computed. This is an estimate, not a measured drawing value. Only one hard number supports it: Dubai Municipality villa details show a 200 mm minimum beam and column width (search summary, file not opened), so the beam is flush with a 200 mm block wall.

2. Concrete one-way loss at 3.2 GHz for 200 mm is 18 dB in the ITU model and 40 to 53 dB in NIST measurements. Both are real numbers from files I read. NIST is for new lab concrete. I found no measured number for old dry villa concrete. I set likely at 30 dB (my judgement, estimate) and ask the lead to run 18, 30 and 51 dB. At 30 dB or more a beam or slab is opaque to a radar with a two-way budget of 60 dB or more.

3. Windows and metal doors are not apertures. Low-E double glazing loses 15 to 50 dB one way (mean 24 to 26 dB, 0.4 to 2.7 GHz, measured). A steel-skin door loses 43 dB at 6.75 GHz (measured, 3 GHz not measured). A solid wood door loses about 6 dB at 6.75 GHz. So the hollow block wall (11 to 15 dB) is easier to pass than a coated window or a metal door.

## Concrete: the NIST number re-derived (question 2)

I downloaded https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf (read in full for the tables), ran pdftotext, parsed the dB regression tables (Tables 4.4 to 4.12, 4.19) and evaluated each sixth or ninth order polynomial with exact fractions, matching coefficients to curves by column position. Loss is minus the table value, "received signal magnitude relative to free space".

| Curve | What | 1.6 GHz | 2.0 GHz | 3.2 GHz | 4.8 GHz |
|---|---|---|---|---|---|
| C88H / C88L (table 4.11, same coefficients in table 4.19d) | 203 mm batch 8 | 32.2 | 34.7 | 50.8 | 54.5 |
| 203 mm, all 8 batches | range | 26.4 to 33.1 | 28.6 to 34.9 | 40.4 to 52.8 | 44.1 to 59.5 (batch 7 lowest, batch 6 highest, a ninth-order fit) |
| 102 mm, all 8 batches | range | 13.0 to 16.8 | 14.1 to 18.0 | 16.6 to 25.0 | 17.1 to 25.8 |
| RC882 (203 mm, 2 percent steel) | | not rechecked | not rechecked | 52.9 | 56.4 |
| RC881 (203 mm, 1 percent steel, 140 mm grid) | | not rechecked | not rechecked | 50.2 | 53.2 |
| RE1H (rebar grid alone, 140 mm pitch, 19 mm bar) | | n/a | n/a | 2.8 | 0.9 |
| CB1 (203 mm hollow block) | | 10.9 | 11.3 | 14.9 | 14.8 |

Checks: C88H at 3.0, 3.2, 4.0, 4.8 GHz gives 50.4, 50.8, 52.2, 54.5 dB, which matches the audit (50.4, 50.8, 54.5). The loss grows in a straight line with thickness (about 23 to 25 dB per 102 mm at 3.2 GHz, 73 dB for 305 mm), so it is absorption, about 2.3 dB per cm. Rebar inside the concrete adds about 2 dB at 2 percent steel (RC882H 52.9 against C88H 50.8 at 3.2 GHz) and nothing at 1 percent (RC881H 50.2). Corrected on 2026-12-23: the 52.9 and 56.4 dB curve was labelled 1 percent here; recomputed from NISTIR 6055 table 4.19d.

The model side: sionna itu.py (/home/hex/Clew/.venv/lib/python3.12/site-packages/sionna/rt/radio_materials/itu.py, read) has concrete eps 5.24, sigma = 0.0462 f^0.7822. My closed-form normal-incidence slab for 203 mm gives 11.0, 13.0, 18.0, 24.3 dB at 1.6, 2.0, 3.2, 4.8 GHz (the audit had 17.8 at 3.2 GHz, same method within 0.2 dB).

What the conflict means: to reproduce 50.8 dB at 203 mm and 3.2 GHz a slab with eps 5.24 needs sigma 0.345 S/m. The ITU value at 3.2 GHz is 0.115 S/m. NIST batches imply 0.27 to 0.35 S/m, about 2.4 to 3 times the ITU value. NIST says the specimens were 1 m by 1 m, cast in a lab, tested with horns 1 m away and an aluminium shield, and the cylinders were 28 day water cured. I found no statement of the age or dryness of the panels at test (the word "Dry" in the specimen tables is a label, not a drying time). A 200 mm panel takes many months to dry, so I think NIST concrete is wetter than a villa beam several years old. I think the ITU value is closer to dry concrete and NIST closer to young or damp concrete. UAE adds salt (chloride) in aggregate and humid coastal air, which push the number up again. So I would not use 18 dB as the only case. This is a judgement, status estimate.

Other measured data I opened:
- Zhekov et al. 2018 (https://vbn.aau.dk/ws/files/287592036/mat_attenuation_VBN.pdf, read in full, 0.4 to 2.7 GHz): 99 mm solid concrete block 4.3 dB mean; 212 mm cavity concrete block 13.2 dB (V) and 12.4 dB (H) mean. No solid slab.
- Giri, UNM Interaction Note 624 (https://summa.unm.edu/notes/In/IN624.pdf, read in part): repeats the NIST C88 fit, and quotes a low-frequency reference that dry concrete has sigma 0.001 to 0.01 S/m and eps 5 to 10 depending on water. This is far below both numbers above, which shows how wide the spread is. The fitted parameters in my text extraction were garbled, so I do not use them.
- 3GPP TR 38.901 concrete 5 + 4f dB gives 17.8 dB at 3.2 GHz and 24.2 dB at 4.8 GHz (formula line read in arXiv 2203.03813, no wall thickness given, so it matches the ITU number and is not independent). Search summary only: a vendor table "heavy concrete" 22.8 dB at 2.4 GHz and 44.8 dB at 5 GHz without thickness (ibwave blog, summary). Neither has a stated thickness, so I do not rely on them.
- Not obtained: Dalke 2000 (search says it is a calculation study, 100 to 6000 MHz, summary), ITU P.2040 PDF (rejected), ITU-R P.2346 (rejected), Tampere concrete papers (bot check).

Range I would use for 200 mm of old dry villa concrete at 3.2 GHz, one way: 18 dB (optimistic), 30 dB (likely, estimate), 51 dB (hard case, NIST). Two-way is double.

## Question 1: edge beam (details)

- Frame and infill: confirmed by the Dubai Municipality villa insulation drawing description (summary only, the PDF returns the home page) and the Coventry Dubai villa study abstract ("reinforced concrete frame typically remains non-insulated", summary). Saudi study: frame is about 35 percent of wall area (read in part, MDPI Buildings 12(2) 176, Saudi not UAE).
- Beam size evidence: a UAE villa course slide set (slideshare AbaCerCaca, read in part) uses beam depth = 3 times slab depth, giving 25 x 70 cm for a 4-storey villa with 4 m ground floor and 3 m typical floors. An Indian drawing uses 200 x 500 as default (search summary). A search summary of a Gulf villa drawing set lists 200 x 300 and 200 x 400 beams and lintels (Scribd, could not open). No edge-beam depth for a UAE villa was found.
- Floor height: no source for the Gulf floor-to-floor height. The audit has code clear height at least 2.7 m (summary) and the sim uses 3.5 m. I used 3.2 to 4.0 m as asked.
- Whole-length share: no source. Frame practice puts a beam under every slab edge, so 1.0 is likely. Door and window heads add lintels at 2.1 to 2.4 m (estimate).

## Question 3: hollow block (200 mm, plastered)

NIST CB1 (203 mm US ASTM C90 block, measured): 10.9, 11.3, 14.9, 14.8 dB at 1.6, 2.0, 3.2, 4.8 GHz, which matches the audit. Nearby measured values: NYU 22 cm cinderblock wall 13.4 dB co-pol and 10.7 dB cross-pol at 6.75 GHz (arXiv 2405.01362, read in part). Zhekov cavity block 212 mm mean 12.4 to 13.2 dB over 0.4 to 2.7 GHz. All three agree within 3 dB, so I use 11.3, 14.9 and 14.8 dB as likely. Nothing was measured on UAE thermal block with polystyrene in the cores, or on plaster, so the plus 4 dB band in the audit stays. Damp or salty block: no source found, estimate 1 to 8 dB extra one way.

## Question 4: roughness

I did not open Degli-Esposti or Vitucci. The number in the JSON is an estimate. The reason is the Rayleigh smooth limit h below lambda over 8 cos(theta): 2.3, 1.2 and 0.78 cm at 1.6, 3.2 and 4.8 GHz at normal incidence (audit, modelled). Plastered block is rough by a few millimetres, so a plain wall scatters little power below 6 GHz. Measured scattering coefficients in the literature are mostly for whole facades with windows and balconies, which are separate features. This answer is "small below 6 GHz", and is not a measured result.

## Question 5: doors

NYU (arXiv 2405.01362, read in part, 6.75 and 16.95 GHz): solid-core wood door 4.5 cm 5.8 dB co-pol and 7.1 dB cross-pol at 6.75 GHz; steel-skin door 4.7 cm 43.2 and 41.8 dB at 6.75 GHz, 58.5 and 56.4 dB at 16.95 GHz; birch plywood 2 cm 2.4 dB at 6.75 GHz. The ITU model for 40 mm wood gives only 1.0 dB at 3.2 GHz, so it is too optimistic for a real solid-core leaf. 3 GHz was not measured. The share of villas with a metal front door has no source.

## Questions 6, 7: ceilings, ducts, walls, gates

No primary source found for any of these. Dubai contractor blogs (summary only): ceilings 2.7 to 3.0 m, false ceiling drop 10 to 30 cm. LG ducted unit 692 mm deep by 245 mm high (summary). Palm Jumeirah villa brief (summary): ducted units above the false ceiling. Al Raha rules list gypsum false ceiling (audit, read in full). Boundary wall height, gate width and gap are estimates. The audit says the code text read gives no wall height.

## Question 8: glass

Zhekov 2018: 10 modern low-E windows, 0.4 to 2.7 GHz, mean 23.6 dB (V) and 26.3 dB (H), worst about 50 dB for window 1 (V) and window 3 (H). NYU: 2 cm low-E sliding window 29.7 dB co-pol and 15.4 dB cross-pol at 6.75 GHz, 3 cm tinted low-E curtain wall 33.7 dB co-pol; clear 1 cm glass 3.6 dB. Aalborg "modern attenuation" paper (read in part): a 3-layer glass building about 30 dB almost flat over 2 to 18 GHz. Frames: no measured number found.

## Question 9: rebar

No UAE spacing found. NIST grids: 19 mm bars at 140 mm pitch cost 2.8 dB at 3.2 GHz and 0.9 dB at 4.8 GHz when alone (my evaluation of RE1H). In concrete the added loss is about 2 dB. Pitch 0.10 to 0.20 m is an estimate.

## Conflicts

- Concrete 18 against 51 dB: shown above. Use three cases.
- Giri low-frequency conductivity (0.001 to 0.01 S/m) against NIST (0.27 to 0.35 S/m) and ITU (0.115 S/m): the Giri value is a low-frequency range and does not apply at 3 GHz.

## STOPPED (sources refused, failed or skipped)

- ITU-R P.2040 PDF: rejected by the ITU server; replaced by sionna itu.py.
- ITU-R P.2346 PDF (3.5 GHz building entry loss): rejected.
- Tampere concrete types and Tampere residential papers: bot check page.
- Dubai Municipality villa section Type 2 and Type 6 PDFs: home page returned.
- Dubai Building Code 2021 PDF: 404.
- Scribd villa structural sets (two): title page only. Coventry villa insulation study: 403. Muqaibel UWB through-wall paper (core.ac.uk): 403. uml.edu SPIE and 2006 dielectric papers: 404. fliphtml5 document: 403.
- Skipped for time (hard stop 20:12): Degli-Esposti and Vitucci scattering papers, Dalke 2000, 3GPP TR 38.901 table, Arabic searches beyond two, damp block measurements, Wilson 2002, gate and duct sources.
- I also added rows to LINKS_FOR_YOU.md. One row held an address I built myself (P.2040-3 name) and I appended a withdrawal row.
