# Human RCS versus look-down (elevation) angle, 1.5 to 5 GHz (checked 2026-12-14)

## 1. Answer in five lines

1. No source I could open gives human RCS at 0, 15, 30 and 45 degrees look-down in the 1.5 to 5 GHz band, for a standing person, a lying person, or an animal. The elevation sweep we need was not found.
2. So I cannot say, from a measurement or a full-wave run, that RCS falls or holds by N dB at 30 or 45 degrees. Every human RCS value I could read is at 0 degrees elevation (horizontal), azimuth sweeps only.
3. The only elevation-resolved human data I found exist at Ku-band (about 15 to 17 GHz): Sandia SAR passes at 7, 18 and 35 degrees grazing. I could not open the numbers (OSTI timed out). Their text says mean RCS does not depend on stance. That is weak, wrong band, and not read in full.
4. Nothing found supports the claim that a real standing person drops 12 dB from above, and nothing found refutes it. Our summed-ellipsoid drop (-0.1 to -12.8 dBsm) stays unchecked against any real body.
5. Confidence that the drop is a model artifact: low to moderate, from physics reasoning only (mine, below). The cheap experiment in section 4 settles it.

## 2. Table

Status tags: [full text] = I read the text and the quoted numbers; [abstract only] = abstract or search record only; [lead to verify] = a search result named it and I did not open it.

| Source | Year | Method | Frequency | Posture | Elevation angles | RCS values | Link | Status |
|---|---|---|---|---|---|---|---|---|
| Raynal, Burns, Bickel, Dunkel, Doerry (Sandia), "Radar cross section statistics of dismounts at Ku-band", SPIE 8021, 80210D, DOI 10.1117/12.882873 | 2011 | measured, SAR spotlight passes | Ku-band (about 15 to 17 GHz) | standing, other stances, three body sizes | abstract says "across aspect and elevation angle"; slides list 7, 18 and 35 degrees grazing, VV (HH at 35 degrees) | none read. A search summary says "independence of the mean RCS value across dismount stance" holds, which is about stance, not elevation | https://journals.spiedigitallibrary.org/conference-proceedings-of-spie/8021/80210D/Radar-cross-section-statistics-of-dismounts-at-Ku-band/10.1117/12.882873.full ; report https://www.osti.gov/servlets/purl/1108349 ; slides https://www.osti.gov/servlets/purl/1141282 | [abstract only]. Best lead. OSTI fetches timed out. A person with a browser should open the report, find the standing-person tables at 18 and 35 degrees |
| Dogaru, Le, "Validation of Xpatch Computer Models for Human Body Radar Signature", ARL-TR-4403 | 2008 | simulated (Xpatch vs FDTD) | 1 to 3 GHz plus others | standing man | search summaries say 0 degrees elevation only; plots vs frequency and azimuth, VV and HH | none read | https://apps.dtic.mil/sti/pdfs/ADA478991.pdf | [lead to verify]. My fetch returned an HTML error page, not the PDF |
| Dogaru, Le, ARL-TR-5041 | 2009 | simulated | not confirmed | standing human with and without rifle | azimuth only per summary | none read | not opened (DTIC) | [lead to verify] |
| Le, Dogaru, airborne signature of dismounts in UHF, L, Ku, Ka band (ARL) | not confirmed | simulated (FDTD, Xpatch) | UHF 0.3 to 0.5, L 1.2 to 1.5, Ku 15.2 to 18.3, Ka 33.4 to 38.6 GHz | standing men | "airborne" in the title suggests look-down angles, not confirmed | none read | second-hand via Manfredi 2020 | [lead to verify]. L-band 1.2 to 1.5 GHz is close to our band. This is the report most likely to hold what we need. I could not find its number |
| Singh, Ram, Vishwakarma, "Simulation of the RCS of dynamic human motions using VR data and ray tracing", IEEE Radar Conf. | 2018 | simulated (SBR), checked against 24 GHz measurement | 24 GHz | moving poses | abstract and text: aspect angle in azimuth; no elevation sweep found by keyword search of the text | none relevant | https://essrg.iiitd.edu.in/wp-content/uploads/2021/07/Simulation_of_the_radar_cross-section_of_dynamic_human_motions_using_virtual_reality_data_and_ray_tracing.pdf | [full text, keyword search only]. Says "elevation" appears nowhere except an unrelated SAR sentence. Its intro says primitive (ellipsoid) models are "an unreliable tool for predicting the RCS of the human body especially at high frequencies" |
| Deep, Ram et al., "Polarimetric Radar Cross-Sections of Pedestrians at Automotive Radar Frequencies", arXiv 1910.13706 | 2019 | simulated (ray tracing), 77 GHz vs measured | 24 and 77 GHz | walking pedestrian | incident angle phi_i = 0, 45, 90 degrees in azimuth; the word "elevation" does not occur in the text | text: co-polarised values "range from -10 dBsm to +5 dBsm" at 77 GHz, azimuth | https://arxiv.org/abs/1910.13706 | [full text, keyword search]. No elevation data. Optical regime at 77 GHz, not ours |
| Fortuny-Guasch, JRC report on pedestrian dummies and humans | 2012 | measured | 24 and 77 GHz | standing | azimuth only (abstract) | "RCS averages of the available dummies are slightly below those of the humans" | https://publications.jrc.ec.europa.eu/repository/handle/JRC78619 | [abstract only] |
| Manfredi et al., PIER C 100 | 2020 | PO model vs measured | 23 to 28 GHz | standing adult | azimuth only (checked: the words elevation, grazing, look-down do not occur in the PDF text) | measured average -3.75 to -4.37 dBsm (from earlier note lit_pointbody.md) | /home/hex/Clew/326038355.pdf | [full text] |
| Schultz, Burgener, King, Proc. IRE 46(2) | 1958 | measured | 0.41 to 9.4 GHz, includes 2.89 GHz | standing | horizontal only | 2.89 GHz monostatic -7.0 to -1.4 dBsm over aspect and polarisation (see lit_pointbody.md) | https://www.worldradiohistory.com/Archive-IRE/50s/IRE-1958-02.pdf | [full text] (read earlier). No elevation |
| Remcom/NIST, PO human model vs 28.5 GHz | not confirmed | simulated and measured | 28.5 GHz | chest of a breathing human | subject elevation offsets of -3.7 to +7.7 degrees are body-part positions, not a sweep | path-loss RMSE 2.1 dB | /home/hex/.claude/projects/-home-hex-Clew/ff8a5184-172f-4f85-b3bd-c4c7d4730522/tool-results/webfetch-1797202489489-2957wu.pdf | [full text, keyword search]. Not an elevation study |
| Chen / Ram / Abdulatif ellipsoid models | various | model | n/a | n/a | n/a | the formula we use | see lit_pointbody.md | no elevation validation found |
| Sea lion modal RCS, IET Radar Sonar Navig. | 2024 | calculated | 24 and 77 GHz | marine mammal | beam exposure, no sweep | HH "-48 to -26 dBsm" at 24 GHz, "-48 to -28 dBsm" at 77 GHz (search summary) | https://doaj.org/article/4d3d63ba887e43eaa9607f3b0501e13d | [abstract only]. Not a cat or dog, wrong band, but the only calculated mammal RCS I found |
| TI application note SWRA593 | n/a | measured detection ranges | 77 GHz | small and large dog in object list | none | no RCS value, ranges only | https://ti.com/lit/SWRA593 | [abstract only] |
| Drone RCS (TU Delft thesis, NATO STO MSG SET-183) | 2022 to 2023 | measured | 24 GHz and others | drones, not people | elevation sweeps for drones | not human | https://repository.tudelft.nl/file/File_0cada5cc-e3d3-44da-9c98-67cac7ac4dc6?preview=1 | [abstract only]. Shows only that elevation is measured for drones, nothing for humans |

Lying person: no RCS value at any frequency or elevation found. Cat or dog: no RCS value found at any frequency (agrees with lit_pointbody.md section 4). UAV search and rescue radar (Fraunhofer UAV-Rescue, 24 GHz, vital signs) detects people through their motion and gives no RCS. Avalanche or rubble victim detection: no RCS paper surfaced.

## 3. Searches run (all via web search tool, 2026-12-14)

1. human radar cross section elevation angle look-down UAV drone radar detection of people on ground RCS
2. Dogaru human body radar signature Xpatch elevation angle RCS standing man
3. pedestrian RCS elevation angle simulation human body radar cross section vs elevation
4. Raynal radar cross section statistics of dismounts Ku-band elevation angle HH VV standing human dBsm
5. human radar cross section depression angle airborne GMTI dismount RCS versus elevation measured
6. pedestrian radar cross section 77 GHz elevation angle dependence measured simulated dBsm
7. radar detection of people from drone search and rescue human RCS lying person ground 5.8 GHz OR 24 GHz OR 2.4 GHz
8. radar cross section of a dog OR deer OR sheep OR cattle OR wild boar measured aspect angle microwave frequency
9. human body RCS physical optics simulation elevation angle 2.4 GHz through-wall radar 3D aspect FEKO
10. separability of human body parts frequency lookdown angle walking humans micro-Doppler modeling
11. human RCS grazing angle 30 degrees 45 degrees standing person radar cross section decrease overhead radar
12. ceiling-mounted radar person fall detection human radar cross section elevation angle model ellipsoid lying person RCS
13. Doerry Raynal Bickel Burns dismounts Ku-band RCS statistics standing person mean dBsm grazing 18 35 conclusions (extended)
14. Ku-band dismount RCS 18 degrees 35 degrees grazing standing person mean RCS dBsm Sandia SAR
15. animal radar cross section dog cat pet measured 24 GHz OR 60 GHz OR 77 GHz mmWave RCS dBsm small animal
16. 2025 drone-mounted radar human detection RCS elevation angle person ground measured dBsm UAV radar pedestrian
17. Dogaru Le human RCS elevation angle FDTD Xpatch standing human L-band UHF airborne radar dismount signature
18. "Medium Person" standing RCS dBsm Ku-band 35 degree grazing dismount slides Sandia

Fetch problems: osti.gov (all pages) timed out after 30 s, and curl from the shell returned nothing, so the Sandia numbers stayed unread. DTIC returned HTTP 403 or an HTML error page. SPIE full text returned empty. I did not bypass the shell sandbox to force the downloads.

## 4. Reasoning from physics (mine, not from a source)

- A standing body seen from 30 to 45 degrees above still shows the head top, both shoulders, the chest at a slant, and the ground-body corner. At 3 GHz (wavelength about 10 cm) these parts are 1 to 4 wavelengths across, so the optical-region ellipsoid formula is outside its range and the real return is a sum of edge and creeping contributions that vary slowly with angle. That favours a smaller drop than the ellipsoid sum, but it is a judgement, not a measurement.
- The measured horizontal spread at 2.89 GHz is only 3 to 5 dB between front, side and rear (Schultz, see lit_pointbody.md). A body that varies this little in azimuth is unlikely to lose 12 dB in elevation, because azimuth and elevation both rotate a lumpy 1.7 m body of similar width and depth. This is an argument by analogy only.
- A vertical body seen from above also gains ground bounce. The floor image of the body adds a second path. Above 30 degrees the floor path and direct path are separate in range only if the radar has more than about 1 m range resolution, so they sum in one cell. This can raise or lower the cell by several dB depending on phase.

## 5. What would settle it: one cheap experiment

Measure a person at several look-down angles with the radar we have, at one range, and compare with a reference of known RCS.
1. Put a trihedral corner reflector or a metal sphere of known RCS at the same range and height as the person's torso centre. Record its return at each radar height.
2. Raise the radar (or lower the person to a stool and step ladder) so the geometry is 0, 15, 30 and 45 degrees below horizontal at constant slant range (for example 4 m). Keep polarisation fixed.
3. At each angle record the person's peak return, standing still, facing the radar, in the same clothes, then facing sideways, then lying on the floor with head toward the radar. Average 10 frames each to damp the fade.
4. Report person minus reference in dB per angle. If the person falls by 10 dB or more at 45 degrees, the drop is physics and the echo-strength rule needs another feature. If the drop is 3 dB or less, the ellipsoid sum is the artifact and we should flatten the elevation term in the simulator.
Cost: one hour, one ladder, no purchases. Also ask someone with browser access to open OSTI 1108349 (Sandia, 18 vs 35 degrees grazing, standing person tables) and DTIC ADA478991, both of which I could not read.
