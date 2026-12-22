# How MIT and others built through-wall imagers, and what Clew takes from each

Written 12 Dec 2026. "Read" means the full text was read in this session; "summary" means only a search summary or abstract was read, so those numbers need a check before they go in the paper.

## Systems

| Group, system | What it does | Key numbers | Read? |
| --- | --- | --- | --- |
| MIT Lincoln Lab, real-time through-wall MIMO radar (Ralston, Charvat, Peabody 2010) | Video-rate images of a person walking behind a concrete wall, from 6 m away | FMCW 2 to 4 GHz, 1 ms chirps, 2 W peak at 50% duty; 13 transmit and 8 receive elements switched one pair at a time (44 pairs used); 16-bit ADC at 1.25 MS/s; range migration (Stolt) imaging; 10.8 images/s on a PC, 70 images/s on a 2008 GPU; human 3 m behind 10 cm solid concrete, signal-to-clutter over 15 dB; modelled range 20 m through 20.3 cm concrete with 90 dB two-way loss; 7.5 cm down-range, at most 45 cm cross-range | read |
| MIT CSAIL, WiTrack (Adib, Kabelac, Katabi, Miller, NSDI 2014) | 3D position of one moving person through a wall | FMCW 5.56 to 7.25 GHz (1.69 GHz), own front end on a USRP; 1 transmit and 3 receive antennas in a T; median error through a wall 13.1 cm (x), 10.25 cm (y), 21.0 cm (z) | read |
| MIT CSAIL, Wi-Vi (Adib, Katabi, SIGCOMM 2013) | Detects and counts up to three moving people through a wall with Wi-Fi | 2.4 GHz, 20 MHz; 2 transmit, 1 receive; nulls the wall echo at the receiver; uses the person's own motion as the antenna aperture (inverse SAR) | summary |
| MIT CSAIL, RF-Capture (Adib, Hsu, Mao, Katabi, Durand, SIGGRAPH Asia 2015) | Coarse human figure through a wall | Coarse-to-fine 3D search; body parts reflect like mirrors, so different parts show at different moments and are stitched over time; body-part identification 99.13% at 3 m, 76.4% at 8 m | summary |
| UCSB, Mostofi lab (Karanam, Mostofi, IPSN 2017) | 3D image of a closed area with two drones, Wi-Fi power only | Under 4% of the measurements a full scan would need, using sparsity; Markov random field per voxel; off-the-shelf parts | summary |
| Villanova and others (Lagunas, Amin, Ahmad, Nájar, J. Electron. Imaging 2013) | Interior walls from outside | Dictionary of walls parallel or perpendicular to the front wall; a second dictionary of corner returns where perpendicular walls meet, which gives wall extents and the perpendicular walls; simulated data, with a lab test in the EUSIPCO 2012 version | summary |
| US Army Research Lab (Le, Dogaru, Nguyen, Ressler, IEEE TGRS 2009) | Impulse radar driven past an empty barracks | Stripmap SAR; images from two sides combined to get the full layout | summary; the DTIC reports refused download (HTTP 403) |
| DARPA VisiBuilding (Baranoski, about 2006 to 2008) | Building layout, people and materials from outside | Three technical areas: how signals enter buildings, where to put the sensors to learn the most, and model-based 3D reconstruction under multipath | summary |
| UCL, ThruMapper (Tan, Chetty, Jamieson, HotMobile 2017) | One robot maps walls hidden behind other walls | Iterative transmit nulling and receive cancellation to isolate one wall at a time | summary |
| Camero Xaver 1000 (product) | 3D through-wall imager placed against a wall | 42 m maximum detection range, 120 degree field of view, 15.5 to 16.5 kg, 10.1 inch screen; Xaver 100 and 400 data sheets say 3 to 10 GHz | summary |
| Human against dog, stationary, through a wall (MDPI Remote Sensing 2019) | UWB radar, 8 people and 5 beagles, 130 recordings | SVM on 12 features, cross-validated ROC AUC 0.9993 | summary |

## Patterns, and what each changes in Clew

| # | Pattern | Who | Change in Clew | Test |
| --- | --- | --- | --- | --- |
| 1 | Precompute everything that does not change between frames (calibration, matched filter, interpolation tables); each frame then costs only FFTs | MIT LL | People images reuse the path lengths per stop: `sim/lab/people_fast.py`, image identical to the old code (difference 0.0) | measured run time against 1.8 h |
| 2 | Remove the wall echo before the ADC with a narrow analog filter (a range gate), so the ADC's range goes to what is behind the wall | MIT LL | Kit 2 receiver gets an IF high-pass or band-pass after the mixer that rejects echoes nearer than the facade's inner face | bench X-test: dynamic range left for a target 3 m behind a block wall, with and without the filter |
| 3 | Subtract a frame from several frames back, not only the previous one, so slow movers show | MIT LL; WiTrack uses a short and a long window | People test: compare frames at more than one lag inside each 10 s stop | rerun people with two lags |
| 4 | After subtracting the background, take the nearest strong echo (the "bottom contour"): a multipath echo off a person travels a longer path than the direct echo, so it arrives later (WiTrack section 3.3) | WiTrack | Drop a motion blob that lies farther away along the same bearing as a stronger, nearer blob | count extra blobs before and after |
| 5 | Reject jumps a body cannot make; carry a still person forward from the last place they moved; smooth with a Kalman filter | WiTrack | Track people across stops; a person seen at one stop must be near the same place at the next | false blobs per scan |
| 6 | Calibrate on a known target: a vertical copper pole 1.5 m tall, 2.54 cm across, 3 m out | MIT LL | Add the pole to bench test X1 (USD 10 to 20 of copper pipe, assumed price) | pole lands at its tape-measured spot |
| 7 | Search coarse first, then fine near what was found | RF-Capture | People image on a 0.3 m grid, refined to 0.1 m only near peaks | same detections, run time ratio |
| 8 | Interior walls run parallel or perpendicular to the front wall; corners give the perpendicular ones | Lagunas et al. | Already the plan search plus Pauli corners; their result is simulated too, so it is not proof | third villa, real wall |
| 9 | Decide where to put the sensor to learn the most | VisiBuilding | The app tells the officer where to stop and which way to turn the panel, using the plan search's predicted corners | corner energy with and without guidance (`corner_geom.py` predicts +5 to +7.5 dB from a 40 degree turn) |
| 10 | Two sides of the building gave ARL the full layout | ARL 2009 | One side is Clew's limit; a second pass from the car on another street, where there is one, is the fallback | none tonight |
| 11 | Video rate matters for the operator: a person who moves is understood from the motion | MIT LL | The iPad view updates at least once per second; motion blobs drawn as they appear | latency gate M6 |

## Limits of this note

- Two of the eleven sources were read in full. The rest are search summaries; their numbers are marked "summary" and need a check against the paper.
- The ARL human radar cross-section values (ARL-TR-4403) could not be read: DTIC refused the download. The people rule's -14 dBsm line still rests on the earlier sources in the plan.

## Sources

- [Ralston, Charvat, Peabody, Real-time through-wall imaging using a UWB MIMO phased array radar (MIT LL)](https://archive.ll.mit.edu/mission/space/Thru-wall%20Imaging%20with%20realtime%20radar.pdf)
- [MIT LL slides, Real-time through-wall imaging](https://archive.ll.mit.edu/mission/space/Real-time%20Through-wall%20Imaging.pdf)
- [MIT News 2011, Seeing through walls](https://news.mit.edu/2011/ll-seeing-through-walls-1018)
- [Adib et al., 3D Tracking via Body Radio Reflections, NSDI 2014](https://www.usenix.org/conference/nsdi14/technical-sessions/presentation/adib)
- [Adib, Katabi, See Through Walls with Wi-Fi! (Wi-Vi)](https://www.mit.edu/~fadel/papers/wivi-paper.pdf)
- [Adib et al., Capturing the Human Figure Through a Wall](https://people.csail.mit.edu/hongzi/content/publications/RFcapture-TOG.pdf)
- [Karanam, Mostofi, 3D through-wall imaging with drones and Wi-Fi](https://web.ece.ucsb.edu/~ymostofi/3DThroughWallImaging.html)
- [Lagunas et al., Determining building interior structures using compressive sensing](https://upcommons.upc.edu/entities/publication/60efb1df-2e1d-469b-9cf2-71d285c4a641)
- [Le et al., UWB radar imaging of building interior, IEEE TGRS 2009 (record)](https://search.isc.ac/Inventory/49/1243767.htm)
- [Baranoski, VisiBuilding (DTIC)](https://apps.dtic.mil/sti/pdfs/ADA504558.pdf)
- [Tan, Chetty, Jamieson, ThruMapper](https://discovery-pp.ucl.ac.uk/id/eprint/1534611/1/Chetty_hotmobile17-paper21.pdf)
- [Camero Xaver 1000 data sheet (Mallory)](https://www.mallory.com/ASSETS/DOCUMENTS/ITEMS/EN/CAMER-XAVER1000.pdf)
- [Janes, Eurosatory 2022, Xaver 1000](https://www.janes.com/defence-news/news-detail/eurosatory-2022-camero-unveils-latest-through-the-wall-system)
- [Stationary human and dog through a wall, MDPI Remote Sensing 11(21) 2571](https://www.mdpi.com/2072-4292/11/21/2571/htm)
