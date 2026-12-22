# One-side Clew: a live 3D view of a house from one person walking outside

* **Author:** Abdulrahman Tamim
* **Date:** 2026-12-11
* **Status:** draft for clarification; Goldfish review not run yet

## Overview

One person walks along one outside wall of a house holding a radar panel. Within a few seconds a tablet shows a 3D iso view of the inside: walls, doorways, floors, stairs, large furniture and appliances, and people who move or breathe. Each item carries a colour for how sure the system is. Walls the radar could not see directly are drawn dashed and labelled as inferred.

Users: rescue teams at damaged houses and police at standing houses. It replaces two trucks and four sides with one person and one side.

## Strongest achievable version

From one side, updated every 2 s or faster: measured walls facing the operator; perpendicular walls found from corner echoes and filled in by layout rules, labelled as inferred; floors, ceilings and stairs from a tall antenna panel; people placed within about 15 cm; large furniture and appliances as about four classes (metal appliance, large wooden furniture, soft furniture, glass); wall material in about five classes; up to two inside walls deep. A view of every object in the house is ruled out by physics (last section).

## Gaps, as numbers

| Gap | Today | Target | Status of today's number |
|---|---|---|---|
| Walls seen from one side | 23% of wall found (ground floor), 26% (first floor) | 80% or more, with inferred walls labelled | simulated, one truck south, smooth walls |
| Ghost walls from one side | 0% (ground), 46% (first) | under 10% | simulated |
| Ghosts from door frames and wall ends (edge diffraction) | 23 to 51% | under 10% | simulated, four sides |
| Position accuracy needed while walking | about 1 to 2 cm | met over each 2 to 3 m stretch | modelled: one eighth of the 15 cm wavelength |
| Position drift of a phone-grade tracker | 0.4 to 1% of distance, so 1 to 3 cm per 3 m | under 2 cm per stretch | source (0.4%, Nissov et al. 2026) and assumed (1%) |
| Inner-wall echo after crossing the outer wall | about 31 dB weaker | enough margin for 2 inside walls | modelled |
| Furniture in the simulation | none | 10 to 15 pieces per house, real materials | not built |
| Imaging time | 27.9 s for 57,072 antenna pairs on one CPU core | 2 s or less for one side | measured |
| Height | two horizontal slices | full 3D | not built |

## Routes around each gap

**Perpendicular walls** (largest gap):
1. **Corner echoes.** Where a perpendicular wall meets a facing wall or the floor, the corner bounces the wave straight back. Source: Lagunas, Amin and co-authors, SPIE 2013 corner-reflector follow-up; their lab test found this weaker than a second side.
2. **Use the multipath instead of removing it.** Echoes that bounce off two walls carry the position of the hidden wall. Source: RISE, Zhou, Dodds, Afzal and Adib, CVPR 2026 ([arXiv 2511.14019](https://arxiv.org/abs/2511.14019)): 16 cm mean wall error from one static radar. It works inside the room at millimetre waves and needs people moving, so it does not transfer directly.
3. **Layout completion.** A model trained on many floor plans fills walls between the corners and wall ends it does see. Sources: CWSNet, corner and wall fusion for through-wall radar ([BIT, 2026](https://pure.bit.edu.cn/en/publications/cwsnet-a-building-layout-sensing-network-with-corner-and-wall-inf/)); RISE trained its completion on 35,000 real floor plans. Inferred walls must be drawn differently from measured ones.
4. **Turn one corner.** If the operator can walk 3 to 4 m along a second face, most perpendicular walls come back (our four-side runs: 77 to 92% of wall found).

**Ghosts from door frames and wall ends:**
1. Remove point echoes first, then image walls (CLEAN, Högbom 1974).
2. A joint model with walls as lines and corners as points (sparse Bayesian wall and corner model, PIERS 2024).
3. Keep the points as features: a pair of door-frame points is a doorway.

**Position while walking:**
1. **Use the outer wall as a ruler.** The outer wall's echo phase tracks how far the panel is from the wall at every step (source: US patent 7978124, motion compensation for hand-held radar).
2. Image each 2 to 3 m stretch on its own and add the stretches by power, as experiment E8 did across trucks.
3. Visual-inertial tracking on the panel, plus small radio tags stuck on the outside wall as reference points.

**Furniture and objects:**
1. Add furniture to the simulated house with ITU material values (wood, chipboard, metal, glass, plasterboard; sofas approximated).
2. Find blobs, then classify them by size, strength and how the echo changes from 1 to 3 GHz (DRDC 3-D through-wall imagery: threshold, segment, classify with 14 features per blob).
3. People from motion: breathing and limb movement (RF-Capture, Adib et al., [SIGGRAPH Asia 2015](https://people.csail.mit.edu/hongzi/content/publications/RFcapture-TOG.pdf)).

**Live 3D:**
1. A tall panel, for example 60 cm high, gives height. The Camero Xaver 1000 claims a 3D view, 120° wide and tall, and 42 m range ([datasheet](https://www.mallory.com/ASSETS/DOCUMENTS/ITEMS/EN/CAMER-XAVER1000.pdf)).
2. Move the mirror imager to the GPU and update only the newest stretch at each step.

## Builder against skeptic

- **Builder:** one side plus corner echoes, point removal and layout completion can reach most of the layout. Motion already finds people in every layout we tried.
- **Skeptic:** one side finds 23 to 26% of wall today. Completion can draw walls that are not there. A furnished room is harsh clutter (Penn State, radar signatures of furniture, 2015). The Xaver 1000 already sells a one-side 3D view.
- **Question that decides it:** on three furnished, held-out simulated houses with edge diffraction on, does one side plus corners plus completion reach 80% of wall found (inferred walls labelled) with under 10% ghosts? Milestone M3 answers it. Until then the builder's path stands, with the skeptic's test attached.
- **Difference from the Xaver 1000:** the whole house instead of one room, several floors, materials, and hidden walls shown as labelled guesses.

## Goals

1. **Walls:** 80% or more of wall shown (measured plus inferred, inferred labelled), ghosts under 10%, wall error under 30 cm, on three held-out furnished simulated houses with edge diffraction on.
2. **People:** within 0.5 m in 95% of scans, false alarm in 5% of empty scans or fewer.
3. **Furniture:** objects 0.5 m or larger detected in 70% of cases, class right in 70%.
4. **Live:** map update in 2 s or less on a laptop GPU.
5. **Walking:** all of the above with phone-grade position error (1% drift).

## Non-goals

Objects smaller than about 20 cm. Anything behind metal. More than two inside walls deep. Telling who a person is. Millimetre-wave imaging, which does not pass through walls.

## Path, cheapest proof first (each step logged in plan section 20, each with a gate)

| Step | Work | Gate (pass or fail) |
|---|---|---|
| M0 | Furnished house: add 10 to 15 furniture pieces with ITU materials to `sim/building.py`; draw the true iso view | scene builds; Sionna runs one side; furniture appears in the truth file |
| M1 | One person walking: panel positions along one side at 1 m and at chest height and pole height, with position error at 0.4% and 1% drift; image with today's method | baseline scored (expected near 23% of wall found) |
| M2 | Remove point echoes first (CLEAN), then image walls; blobs for furniture and people | ghosts under 10% with edge diffraction on |
| M3 | Corner echoes plus layout completion, rule-based first, learned later on generated houses | 80% of wall shown on held-out houses, inferred walls labelled |
| M4 | Furniture and material classes | class right in 70%, from the confusion table |
| M5 | Live: GPU imaging, update per step | update in 2 s or less |
| M6 | Bench test with a software radio through one real wall (costs money: ask first) | person found behind a real wall |

## Alternatives weighed

- **Two trucks on four sides** (current design): best numbers so far, but heavy. Set aside by the author for this product, which must work with one person.
- **A drone circling the house:** sees all sides; kept as a later add-on.
- **Millimetre waves:** fine detail but blocked by walls. Rejected on physics.
- **Wi-Fi signal-strength imaging with drones** (Mostofi, IPSN 2017): proves 3D through walls is possible; images are coarse.

## Ruled out

- **Every object, from one side.** A flat wall reflects like a mirror, so a wall running away from the operator returns almost nothing. Objects much smaller than half a wavelength (7.5 cm) scatter weakly. Every inside wall costs signal.
- **Nearest version that works:** measured facing walls, labelled inferred walls, people, large objects, and materials.
