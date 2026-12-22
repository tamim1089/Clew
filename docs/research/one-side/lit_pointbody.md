# Sources for the point-scatterer body model (checked 2026-12-14)

Status tags: [full text] = I opened and read the text; [abstract only] = abstract or index record only; [not opened] = could not open. Numbers marked "mine" are my own arithmetic from the cited inputs.

Summary of what the sources support:
- Ram et al. 2010 is the precedent: a body of ellipsoid point scatterers (RCS from a closed-form ellipsoid formula) summed coherently, with the free-space propagation factor replaced by an FDTD wall transfer function squared. [full text]
- The ellipsoid formula in the task text is confirmed in a secondary full-text source (Abdulatif 2017) and, in a prolate form with a reflection factor, in Ram 2010. The primary sources (Crispin and Maffett 1965, Ruck 1970, Chen 2011) were not opened.
- Measured human RCS at 2.89 GHz is 0.14 to 1.05 m^2 (-8.5 to +0.2 dBsm) over aspect and polarisation. [full text]
- No cat or dog RCS at 1 to 6 GHz was found.

---

## 1. Ram, Christianson, Kim, Ling (2010)  [full text]

Citation: S. S. Ram, C. Christianson, Y. Kim, H. Ling, "Simulation and Analysis of Human Micro-Dopplers in Through-Wall Environments," IEEE Trans. Geoscience and Remote Sensing, vol. 48, no. 4, pp. 2015-2023, April 2010. DOI 10.1109/TGRS.2009.2037219.
Link: https://essrg.iiitd.edu.in/wp-content/uploads/2021/07/Simulation_and_Analysis_of_Human_Micro-Dopplers_in_Through-Wall_Environments.pdf (author-group copy; I read the PDF locally with pdftotext and looked at the equation pages as images).

What they did (Section II):
- Human model: "primitive-based" scatterers. "We model the human head as a sphere and the rest of the body parts associated with the other bones in the skeleton structure as ellipsoids." Motion comes from motion-capture animation data (skeleton with hip as root, 6 DOF at the hip, 3 DOF per joint), not from an analytic Boulic gait. The Boulic walking model is cited only for the earlier van Dorp and Groen work ("based on the Thalmann model [26]", where [26] is Boulic, Thalmann, Thalmann, Vis. Comput. 6(6), 1990). Their own sources are Sony Computer Entertainment America animation data (Fig. 1 caption).
- Sum of parts, Eq. (2): E_s(t) = A/sqrt(4 pi) * sum_b sqrt(sigma_b(t)) * exp(-j 2 pi f_c 2 r_b(t)/c) / r_b(t)^2. "If we assume no interactions between the different human-body parts and a monostatic radar configuration".
- Ellipsoid, Eq. (3), as printed: sqrt(sigma_b) = Gamma * [ (1/4) pi R_e^4 H_e^2 / (R_e^2 sin^2 theta_e + (1/4) H_e^2 cos^2 theta_e)^2 ]^(1/2), "whose RCS is given in closed form by [27]", with [27] = J. W. Crispin Jr. and A. L. Maffett, Proc. IEEE 53(8), 833-848, 1965. R_e and H_e are radius and length of an ellipsoid with circular cross section; theta_e is the angle between the incident wave and the length axis. This is the task formula with a = b = R_e, c = H_e/2, and with Gamma multiplying the field amplitude.
- Phase centre: "approximated by the point on the surface of the ellipsoid nearest to the radar."
- Flesh: "the relative permittivity of flesh is incorporated into the calculation of RCS via a reflection coefficient Gamma. For Gamma, we use the Fresnel reflection coefficient at normal incidence where the approximate conductivity and the dielectric constant of human body are 2 S/m and 80" (source [28], Gabriel, Gabriel, Corthout 1996).
- Wall coupling (II.B, II.C): 2-D FDTD of the wall alone, "Independent of the human simulation model". Walls: homogeneous concrete (eps_r = 7, sigma = 0.0498 S/m, 19.5 cm) and a cinderblock wall with air holes. Simulation area 1.0 m x 1.5 m, 0.23 ns pulse, results at 2.4 GHz. The wall adds 15 dB loss for the concrete case.
- Hybrid (II.C): "If we ignore any higher order interactions between the human and the wall, this hybridization is quite simple. In principle, it is carried out by substituting the two-way free-space propagation factor between the radar and the phase center of each human-body primitive (e^{-j(2 pi f_c/c) 2 r_b}/r_b^2) by the square of the complex wall transfer function ({H_wall[f_c, r_b]}^2)." A 2-D to 3-D rescale factor, Eq. (5), is applied to H_wall.
- Result: the wall attenuates and fades the Doppler spectrogram "it only introduces very minor distortions on the actual Doppler frequencies" (abstract); simulation checked against 2.4 GHz Doppler-radar measurements.

How it applies here: this is the same split we plan. The body is a sum of point scatterers with closed-form RCS, and the environment enters only through a complex one-way transfer function squared. Our version swaps FDTD for Sionna one-way channels, so H_wall(r_b) becomes h(radar -> p). Differences: they ignore body-wall interaction and use a 2-D wall; they scale the ellipsoid by a Fresnel Gamma (see item 7).

## 2. Ellipsoid RCS formula and validity

Formula in the task text: sigma = pi a^2 b^2 c^2 / (a^2 sin^2 theta cos^2 phi + b^2 sin^2 theta sin^2 phi + c^2 cos^2 theta)^2.

(a) Secondary source with the exact formula  [full text]
Citation: S. Abdulatif, F. Aziz, B. Kleiner, U. Schneider, "Real-Time Capable Micro-Doppler Signature Decomposition of Walking Human Limbs," arXiv:1711.09175 (2017). Link: https://arxiv.org/abs/1711.09175.
Statement, Eq. (2): sigma = pi a^2 b^2 c^2 / (a^2 sin^2 theta cos^2 phi + b^2 sin^2 theta sin^2 phi + c^2 cos^2 theta)^2, "backscattered Radar Cross Section (RCS) of human body segments (sigma) can be approximated as a function of the ellipsoid radii lengths (a, b, c) in (x, y, z) directions respectively, incident aspect angle (theta) and azimuth angle (phi)". It cites Chen's book (their ref [1]) for the 16-part body and van Dorp 2003 (their ref [9]) for the signal model; the Boulic walking model is their ref [8]. They state no validity range that I could find in the text.

(b) Primary sources
- Chen, V. C., The Micro-Doppler Effect in Radar, Artech House, 2011: [not opened]. A search did not return the ellipsoid section. I cannot give a page.
- Crispin and Maffett, Proc. IEEE 53(8), 833-848, 1965 (cited by Ram for the prolate-spheroid form): [not opened].
- Ruck et al., Radar Cross Section Handbook, Plenum, 1970, Eq. (5.1-54): [not opened]. Trott's letter says this equation lacks a factor (see below).
- K. D. Trott, "Stationary Phase Derivation for RCS of an Ellipsoid," IEEE Antennas and Wireless Propagation Letters, vol. 6, pp. 240-243, 2007, DOI 10.1109/LAWP.2007.891521. [abstract only] Per the abstract record: it derives the geometrical-optics expression by evaluating the physical-optics integral with stationary phase; finds "a factor is missing" from Ruck's expression; with it, the bistatic expression reduces to the monostatic one and agrees with published bistatic prolate-spheroid results (Crispin and Siegel; Bowman, Senior, Uslenghi). Source of the index record: https://manuscript.isc.ac/Inventory/49/931553.htm (third-party index).

Validity range: I did not read any source that states it. What the sources support: Trott's abstract says the expression is the geometrical-optics (stationary-phase, physical-optics) result. That is a high-frequency result for a smooth convex, perfectly conducting body, so it needs principal radii of curvature large compared with the wavelength. That condition is my reading of what stationary phase requires, not a quote.  Check (mine): for a sphere a = b = c = R the formula gives sigma = pi R^2, the optical-region sphere value, so it is the geometrical-optics limit.

Applicability warning (mine): at 3.2 GHz the wavelength is 9.4 cm. A forearm (radius about 4 cm) or a cat leg (about 1 to 2 cm) is not large compared with 9.4 cm, so the formula is outside its stated regime for those parts. Torso and head (radius 10 to 20 cm) are marginal.

## 3. Measured human RCS near S-band

(a) Schultz, Burgener, King 1958  [full text]
Citation: F. V. Schultz, R. C. Burgener, S. King, "Measurement of the Radar Cross Section of a Man," Proc. IRE, vol. 46, no. 2, pp. 476-481, Feb. 1958, DOI 10.1109/JRPROC.1958.286919. I read the page scans in the IRE February 1958 issue: https://www.worldradiohistory.com/Archive-IRE/50s/IRE-1958-02.pdf (OCR text; table digits could carry OCR errors, but the extremes match the printed summary).
Setup: CW Doppler method, man about 200 lb and 6 ft, five frequencies 410, 1120, 2890, 4800, 9375 MHz, horizontal and vertical polarisation, five aspects, bistatic angles 0 to 90 degrees.
Summary line: 2890 MHz, "0.140 to 1.05 square meters". Neighbours: 1120 MHz 0.098 to 0.997 m^2; 4800 MHz 0.368 to 1.88 m^2.
Table V, 2890 MHz, monostatic (0 degree bistatic angle), in m^2 (dBsm in brackets, mine = 10 log10):
- Horizontal polarisation: front 0.409 (-3.9), side 0.198 (-7.0), rear 0.613 (-2.1).
- Vertical polarisation: front 0.496 (-3.1), side 0.260 (-5.9), rear 0.719 (-1.4).
- 45 degree front: 0.228 (H, -6.4), 0.294 (V, -5.3). 45 degree rear: 0.268 (H, -5.7), 0.339 (V, -4.7).
Extremes over all entries: 0.140 m^2 = -8.5 dBsm (side, H, 90 degree bistatic), 1.048 m^2 = +0.2 dBsm (rear, V, 30 degree bistatic).
Spread with aspect at fixed polarisation, monostatic: front-to-side about 3 to 4 dB; rear to side about 5 dB. Size: cross section "approximately proportional to the weight of the man" (few tests).
How it applies: this is the number our summed body must reproduce at 3.2 GHz: about -7 to -1 dBsm monostatic for an adult, depending on facing. Our current mesh bodies echo 20 to 50 dB over that, so a target of roughly -4 dBsm front/rear for an adult is a testable check. Single subject, 1958 CW method.

(b) ARL reports by Dogaru and Le  [not opened]
- Dogaru, T., Le, C., "Validation of Xpatch Computer Models for Human Body Radar Signature," ARL-TR-4403, March 2008, https://apps.dtic.mil/sti/pdfs/ADA478991.pdf. The server returned HTTP 403 to my fetches, and a search-engine summary only shows that it has a section "human body RCS" and figures of RCS versus azimuth at 3 GHz, 0 degree elevation, VV and HH. I did not obtain any dBsm value. I also could not confirm the report number ARL-TR-4290 given in the task; I found no such record.
- Le, C., Dogaru, T., "Numerical modeling of the airborne radar signature of dismount personnel in the UHF-, L-, Ku-, and Ka-band," ARL report: cited by Manfredi et al. (below). [not opened]
- Second-hand: Manfredi et al. say Le and Dogaru simulated standing men in UHF (0.3-0.5 GHz), L (1.2-1.5 GHz), Ku (15.2-18.3 GHz) and Ka (33.4-38.6 GHz) with FDTD and Xpatch. No S-band number given.
If you want the 3 GHz numbers from ARL-TR-4403, someone with browser access to DTIC needs to save that PDF.

(c) Related measured numbers outside S-band  [full text]
Citation: G. Manfredi, P. Russo, A. De Leo, G. Cerri, "Efficient Simulation Tool to Characterize the Radar Cross Section of a Pedestrian in Near Field," Progress In Electromagnetics Research C, vol. 100, pp. 145-159, 2020. Local PDF /home/hex/Clew/326038355.pdf.
Table 4/5 (23 to 28 GHz, measurements from Fortuny-Guasch, JRC, ref [15]): human standing, azimuth-and-frequency average -3.75 to -4.37 dBsm over five 1 GHz sub-bands (simulated -5.27 to -5.67 dBsm); look-angle averages measured front -5.47, rear -2.19, right -3.90, left -4.97 dBsm. Not S-band; shows that the full-body average is near -4 dBsm over a decade in frequency, which agrees with Schultz at 2.89 GHz.

(d) WIPL-D note  [full text]
"Single Human Body and Human Crowds RCS," WIPL-D application note RCS_005 (local copy /home/hex/Clew/RCS_005_WIPL-D_Single_Human_Body_and_Human_Crowds_RCS.pdf; page https://wipl-d.com/applications/rcs-scattering/). It shows near-field maps and solver times only. It gives no RCS value in dBsm or m^2 and no aspect. It uses homogeneous body eps_r = 35.5, sigma = 1.36 S/m at 2 GHz. No use for the RCS target; useful only as a skin/body permittivity cross-check near 2 GHz.

## 4. RCS of a cat, dog or similar small animal at 1 to 6 GHz  [not found]

Searches run (five, different wording): (1) "radar cross section of a cat OR dog OR small animal measured S-band C-band dBsm"; (2) "dog cat animal radar cross section measurement m^2 microwave wildlife detection radar mammal RCS" (extended mode); (3) "pet animal radar cross-section mmWave radar dog cat RCS dBsm pet detection vehicle in-cabin radar"; (4) a WIPL-D and Manfredi page check for animals; (5) the human searches above, which also returned animal items.
Result: no measured or computed RCS for a cat or dog at any frequency. What came back instead:
- Birds and bats (not mammals of cat size): a 2025 Royal Society Interface paper on large-bird RCS by T-matrix and WIPL-D modelling, link https://royalsocietypublishing.org/rsif/article/22/231/20250510/235665 [not opened; the search snippet quoted 53 to 260 cm^2 at S-band for large birds]; a bat RCS measurement at 3 cm wavelength (X-band) [not opened].
- A WIPL-D "Full-Wave Monostatic RCS of a Bee" note (RCS_013) [page summary only, no values].
- A TI application note lists a large and a small dog as objects in a range test at 77 GHz [snippet only], with no RCS value.
- Reference lists that quote "human about 1 m^2, bird 0.01 m^2" are unsourced.
Conclusion: for a cat we would have to scale. Schultz found human RCS roughly proportional to weight (item 3a, few tests, one frequency range). Applying that to a 4 kg cat against a 90 kg adult (my arithmetic, an extrapolation, not a measurement) gives about -13 dB below the human value, so about -17 dBsm if the human is -4 dBsm. Treat this as a rough prior, not a source. At 9.4 cm wavelength a cat is only 3 to 5 wavelengths long, so it is in the resonance region, not the optical region.

## 5. Circle fitting of the I/Q arc  [full text of thesis that reprints the paper]

Citation: M. Zakrzewski, H. Raittinen, J. Vanhala, "Comparison of Center Estimation Algorithms for Heart and Respiration Monitoring With Microwave Doppler Radar," IEEE Sensors Journal, vol. 12, no. 3, pp. 627-634, March 2012, DOI 10.1109/JSEN.2011.2119299.
What I read: the accepted manuscript reprinted as Publication P3 in M. Zakrzewski, "Methods for Doppler Radar Monitoring of Physiological Signals," Tampere University of Technology, Publication 1315, 2015, which you saved as /home/hex/Clew/250166802.pdf (public copy https://core.ac.uk/download/250166802.pdf, which returned HTTP 403 to my fetch).
Statements:
- P3 abstract (paraphrase): arctangent combining needs the centre, the amplitude error and the phase error estimated accurately. The Levenberg-Marquardt (LM) centre estimate has lower error than the reference Park method (RMSE under 1 percent for LM and 5 to 13 percent for Park, in simulation), and its computation time stays almost constant as the data set grows.
- Thesis Eq. (3.1) and text, Section 3: B_I(t) = V_I + A_B cos(4 pi d0/lambda + 4 pi x(t)/lambda - theta0 + dphi), same with sin for B_Q. "V_I and V_Q are DC-offset in I- and Q-channels, A_B is the baseband amplitude". "a radially moving target, such as human respiration, forms an arc of a circle with the radius of A_B centered in (V_I, V_Q)." (Fig. 3.1.)
- Thesis Section 5.2.2 (page 45), paraphrase of a sentence the thesis quotes from its ref [120]: the DC offset comes from the electronics and also from the unmodulated reflected signal, meaning reflections from stationary objects and other body parts rather than the moving chest wall. The same page says the centre needs to be recalibrated continuously during a run because it changes with the environment. LM minimises the squared distance from the data points to the fitted circle, d_i = sqrt((I_i - a)^2 + (Q_i - b)^2) - r.
Verdict on the claim: confirmed in the sense that the fitted centre is the DC offset, which includes static reflections, and the radius is A_B, the baseband amplitude of the moving component. A_B also carries receiver gain and mixer scaling, so converting it to an RCS needs the calibrated link budget, which the source does not do. The sources also require a long enough arc: the thesis reports the nonlinear method beats linear demodulation at arc lengths of 13 percent of a full circle or more (Fig. 5.3, Park centre, 37 dB SNR), and the text says that if the arc is short the centre estimate degrades. With three frames the arc is short unless the phase moves by a large fraction of a cycle, so check that against the walk geometry (at 3.2 GHz one radial metre of body motion is 4 pi x / lambda = 134 rad, so any real step spans many cycles; but a body part that moves 1 cm moves 0.67 rad, about 11 percent of a circle). The 3.2 GHz numbers are mine.

## 6. Sionna RT: how specular reflection is computed

Installed code (Sionna RT 2.2.1) in /home/hex/Clew/.venv/lib/python*/site-packages/sionna/rt/  [full text]:
- path_solvers/image_method.py, class docstring: "Image method for evaluating specular chains and specular suffixes candidates ... Images of the sources are computed by reflecting them on surfaces on which a specular reflection occurred ... Tracing is done backward from the targets to the sources ... If intersections with other primitives than the ones computed during the candidates generation are found, then the paths are discarded, i.e., flagged as a non-valid candidate." So a facet decides only whether the path exists (the image ray must hit that primitive), not how strong it is.
- path_solvers/field_calculator.py: at the end of the replay, lines about 356 to 367: `spreading_factor = dr.rcp(ray_tube_length)` and `scaling = spreading_factor*dr.rsqrt(4.*dr.pi)`. In the same file, `ray_tube_length += dr.select(active, length, 0.)` accumulates the segment lengths, so for a specular path the amplitude falls as 1 over the total unfolded length. The docstring says the receive scaling is `lambda/sqrt(4 pi)` ("effective area lambda^2/(4 pi) of an isotropic receive antenna") applied once per path. Facet area appears nowhere in these lines.
- utils/electromagnetics.py, `fresnel_reflection_coefficients_simplified`: `r_te = (cos_theta - a)/(cos_theta + a)`, `r_tm = (eta*cos_theta - a)/(eta*cos_theta + a)`, with `a = sqrt(eta - sin^2 theta)`. This is the infinite-plane Fresnel coefficient evaluated at the local angle.
Technical report: F. Ait Aoudia, J. Hoydis, M. Nimier-David, B. Nicolet, S. Cammerer, A. Keller, "Sionna RT: Technical Report," arXiv:2504.21719 (v3), https://arxiv.org/abs/2504.21719  [full text; I read the PDF locally].
- Eq. (1): a_n = (lambda_0/(4 pi)) C_R^H A_n T_n^(l) ... T_n^(1) C_T, where "The scalar A_n is the spreading factor."
- Section 2.4: "specular reflection and refraction through planar surfaces only alter the ray direction. Diffuse reflection and diffraction alter the shape of the wavefront." So a specular bounce does not change the wavefront curvature, which is the image-of-an-infinite-mirror behaviour.
- Appendix A.7 "Specular Reflection and Refraction": "When a plane wave hits a plane interface which separates two materials ... a part of the wave gets reflected and the other refracted". Plane interface, no edge or size term.
Conclusion for the project: the source and the report agree with your measurement. Specular amplitude equals R(angle) times free-space loss over the full unfolded path, with no dependence on facet area. A flat plate of any size therefore returns the image of an infinite mirror.
Check (mine): at 3 m and R = -1 (metal), the image of the radar sits 6 m away; a mirror returns amplitude lambda/(4 pi * 6 m) per unit transmit amplitude, which corresponds to sigma = pi d^2 for d = 3 m (14.5 dBsm, matching the tonight measurement). The 0.1 m plate at 3.2 GHz by physical optics, 4 pi A^2/lambda^2 with A = 0.01 m^2 and lambda = 0.0937 m, is -8.45 dBsm (computed). Difference: 23.0 dB.
Check of the planned coupling (mine): one-way Sionna channel h = lambda/(4 pi r) (from the two scalings above). Product h1*h2 times sqrt(4 pi sigma)/lambda = lambda sqrt(sigma) / ((4 pi)^(3/2) r1 r2), which is the monostatic radar-equation amplitude sqrt(Pr/Pt) = lambda sqrt(sigma)/((4 pi)^(3/2) r^2) for unit antenna gains. The formula in the task is consistent with the radar equation.

## 7. Skin permittivity near 3 GHz and normal-incidence reflection

Source: C. Gabriel, S. Gabriel, E. Corthout, "The dielectric properties of biological tissues: I. Literature survey," Phys. Med. Biol. 41(11), 2231-2249, 1996; S. Gabriel, R. W. Lau, C. Gabriel, "II. Measurements in the frequency range 10 Hz to 20 GHz," 41, 2251-2269, 1996; "III. Parametric models for the dielectric spectrum of tissues," 41, 2271-2293, 1996. Compilation: C. Gabriel, "Compilation of the Dielectric Properties of Body Tissues at RF and Microwave Frequencies," Brooks AFB report AL/OE-TR-1996-0037, June 1996. Online database (IFAC/ITIS, now redirected to) https://webnir.eu/04-Dosimetry/04-Gabriel.php?lang=gb.
Status: [partial]. I did not open the tables of measured values. The webnir page was read through a fetch tool that returned its four-dispersion Cole-Cole parameter table for skin (dry): eps_inf = 4, sigma_i = 0.0002 S/m, Delta eps_1 = 32 with tau_1 = 7.234 ps and alpha_1 = 0, Delta eps_2 = 1100 with tau_2 = 32.481 ns and alpha_2 = 0.2, terms 3 and 4 zero. I could not independently read that table myself (summary from the fetch tool), so treat the parameters as unverified until compared with the page or the report.
Computation (mine, Python, Cole-Cole form eps = eps_inf + sigma_i/(j w eps0) + sum Delta eps_n/(1 + (j w tau_n)^(1-alpha_n))), engineering sign eps = eps' - j eps'':
- 2.4 GHz: eps' = 38.06, eps'' = 10.79, sigma = 1.44 S/m.
- 3.0 GHz: eps' = 37.45, eps'' = 10.43, sigma = 1.74 S/m.
- 3.2 GHz: eps' = 37.27, eps'' = 10.40, sigma = 1.85 S/m.
Reflection at 3.0 GHz: sqrt(eps) with eps = 37.45 - j10.43 gives n = 6.18 - j0.84 (arithmetic done in Python). Gamma = (1 - n)/(1 + n) = (-5.18 + j0.84)/(7.18 - j0.84). |num|^2 = 26.8 + 0.71 = 27.5 (so |num| = 5.25); |den|^2 = 51.6 + 0.71 = 52.3 (so |den| = 7.23); |Gamma|^2 = 27.5/52.3 = 0.527. In dB: 10 log10(0.527) = -2.78 dB. At 3.2 GHz the same calculation gives 0.526 (-2.79 dB).
Comparison with Ram 2010: their eps_r = 80, sigma = 2 S/m at 2.4 GHz gives |Gamma|^2 = 0.642 (-1.92 dB) by the same formula (mine). Skin with the Gabriel Cole-Cole parameters is therefore about 0.9 dB lower than the value Ram used. WIPL-D's body permittivity (eps_r = 35.5, sigma = 1.36 S/m at 2 GHz) is close to the skin value computed above.
How it applies: the geometric-optics ellipsoid formula assumes a perfect conductor. Multiplying sigma by |Gamma|^2 = 0.53 (-2.8 dB) is the Ram approach with skin permittivity. A cat has fur over skin; no permittivity data for fur was found, so use the same value with a note that it is untested.

---

Not found or not opened, in one list:
- Dogaru and Le ARL human RCS at 3 GHz: DTIC returned HTTP 403 and I did not read the report. I found no record of ARL-TR-4290; ARL-TR-4403 is the likely report.
- Chen 2011, Crispin and Maffett 1965, Ruck 1970: not opened; no page numbers given.
- A source stating the validity range of the ellipsoid formula: none read.
- Cat or dog RCS at 1 to 6 GHz: none found after five searches.
- Gabriel skin parameters and the measured skin table: only the fetch tool's summary of the Cole-Cole table; computed values are mine.
