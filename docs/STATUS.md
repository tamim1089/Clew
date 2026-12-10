# Clew: current status

This is the one page that says what has run, what has a score, and what meets the plan. `tools/verify.py` writes the table; change the code, not the table. To refresh it, run `python3 tools/verify.py status --write docs/STATUS.md` from the project root. The gate ledger is `GATES.md`; what each result takes from the simulator for free is in `docs/realism-register.md`.

Ran: the result file and the script that makes it exist. Scored: the metric fields are present and numeric. Passed: the plan's requirement is met, recomputed from the stored numbers.

<!-- status:begin -->
Measured by `python3 tools/verify.py status --write docs/STATUS.md` at 2026-12-10 21:57 +04. Ran 16 of 16, scored 15 of 16, passed 4 of 16.

| Experiment | What it tests | Ran | Scored | Passed | Result file | Truth it consumes | Next decision it could change |
|---|---|---|---|---|---|---|---|
| E1 | 20 cm wall delay and loss, 1 to 5 GHz | yes | yes | yes | `results/e1/summary.json` | [R13](realism-register.md#r13) | whether wall compensation can use the 5.3 delay formula |
| E2 | breathing rate through a wall, one room | yes | yes | yes | `results/e2/summary.json` | [R13](realism-register.md#r13), [R14](realism-register.md#r14), [R15](realism-register.md#r15) | whether a 30 s dwell per position goes into the scan budget |
| E3 | two-floor building data, wall delay | yes | yes | no | `results/e3/gen_meta.json` | [R9](realism-register.md#r9), [R10](realism-register.md#r10), [R11](realism-register.md#r11), [R12](realism-register.md#r12), [R13](realism-register.md#r13), [R14](realism-register.md#r14), [R16](realism-register.md#r16) | whether Sionna data can test wall compensation, or gprMax is needed |
| E4 | walls rebuilt from echoes, scored on 5.1 | yes | yes | no | `results/e4/e4.json` | [R5](realism-register.md#r5), [R7](realism-register.md#r7), [R8](realism-register.md#r8), [R10](realism-register.md#r10), [R11](realism-register.md#r11), [R12](realism-register.md#r12), [R13](realism-register.md#r13), [R16](realism-register.md#r16), [R17](realism-register.md#r17) | whether back-projection can make a flyable map, or inner walls need another method |
| E5 | inner walls fitted by re-simulating | yes | yes | no | `results/e5/e5.json` | [R5](realism-register.md#r5), [R6](realism-register.md#r6), [R8](realism-register.md#r8), [R9](realism-register.md#r9) | whether fitting by re-simulation is worth more GPU time |
| E6 | path planned on the rebuilt map | yes | yes | no | `results/e6/path.json` | [R1](realism-register.md#r1), [R2](realism-register.md#r2) | whether the drone can fly on the radio map or needs onboard mapping |
| E7 | map quality with 1 to 4 sides | yes | yes | no | `results/e7/e7.json` | [R7](realism-register.md#r7), [R8](realism-register.md#r8), [R12](realism-register.md#r12) | how many trucks, and on which sides |
| E8 | map quality with clock error | yes | yes | no | `results/e8/e8.json` | [R7](realism-register.md#r7), [R8](realism-register.md#r8), [R12](realism-register.md#r12), [R13](realism-register.md#r13) | whether trucks need a shared clock |
| E9 | shadow mode fused with echoes | yes | yes | no | `results/e9/e9.json` | [R8](realism-register.md#r8), [R12](realism-register.md#r12) | whether to add shadow-mode receivers |
| E10 | walls imaged as mirrors | yes | yes | no | `results/e10/e10.json` | [R7](realism-register.md#r7), [R8](realism-register.md#r8), [R10](realism-register.md#r10), [R12](realism-register.md#r12), [R17](realism-register.md#r17) | whether mirror imaging replaces back-projection for inner walls |
| D0 | paper numbers, mission time | yes | yes | yes | `results/drone/d0.json` | [R2](realism-register.md#r2), [R18](realism-register.md#r18) | which vehicle to build (8.6 or 21.00) |
| D1 | 6-DoF dash and stops | yes | yes | yes | `results/drone/d1.json` | [R3](realism-register.md#r3), [R21](realism-register.md#r21) | whether the 6-DoF model is good enough for D2 and D3 |
| D2 | flight along the E6 path | yes | yes | no | `results/drone/d2.json` | [R1](realism-register.md#r1), [R2](realism-register.md#r2), [R3](realism-register.md#r3), [R4](realism-register.md#r4), [R18](realism-register.md#r18), [R21](realism-register.md#r21) | the door speed limit (3, 5 or 8 m/s) |
| D3 | one wall moved 30 cm, 300 runs | yes | yes | no | `results/drone/d3.json` | [R3](realism-register.md#r3), [R4](realism-register.md#r4), [R18](realism-register.md#r18), [R19](realism-register.md#r19), [R21](realism-register.md#r21) | tilt only, canted rotors or gas for version 2 |
| PEOPLE | breathing person found on both floors | yes | yes | no | `results/people2/people2.json` | [R8](realism-register.md#r8), [R9](realism-register.md#r9), [R14](realism-register.md#r14), [R15](realism-register.md#r15), [R22](realism-register.md#r22) | whether the people layer can give the planner its goal |
| CHAIN | radio map to grid to path to flight on an estimated state | yes | no | no | `results/chain/chain.json` | [R5](realism-register.md#r5), [R7](realism-register.md#r7), [R8](realism-register.md#r8), [R9](realism-register.md#r9), [R10](realism-register.md#r10), [R11](realism-register.md#r11), [R12](realism-register.md#r12), [R13](realism-register.md#r13), [R16](realism-register.md#r16), [R17](realism-register.md#r17), [R21](realism-register.md#r21), [R23](realism-register.md#r23), [R24](realism-register.md#r24) | which link of the chain to work on next |

Reason each gate stands where it does (the first unmet check, or the pass):

- **E1**: shift within 2 cm of 5.3 and loss within 2 dB of 5.2 at 1 to 5 GHz
- **E2**: rate 0.2502 Hz, within 0.03 Hz of the injected 0.25 Hz
- **E3**: no stored check of the patched wall delay; raw Sionna gives 10.000 m at every frequency, plan 5.3 expects 10.3223 m
- **E4**: e4/e4.json: 0 of 24 rows meet 5.1, best z4.5_intra_none_global: 14.3 cm / 38% missed / 22% ghosts; e4/noise_free/e4.json: 0 of 24 rows meet 5.1, best z4.5_intra_none_global: 14.4 cm / 32% missed / 23% ghosts
- **E5**: walls at 30 cm or more after the fit: {'g_x5.0': 40.0, 'g_x6.5': 45.0}; mean 25.0 -> 21.0 cm
- **E6**: picked path true_map_r0.3 was planned on the TRUE map; rebuilt-map paths: map_r0.55 gap 0.0 m, map_r0.3 gap 0.0 m, map_r0.2 gap 0.0 m
- **E7**: 0 of 10 side cases meet 5.1, best z4.5_2:S+N: 20.6 cm / 50% missed / 31% ghosts
- **E8**: no clock setting meets 5.1, not even 0 ps (incoherent_per_truck missed 0.466, coherent_0ps missed [0.693, 0.693])
- **E9**: fused map misses 5.1: z1.5 fused 92% missed vs echo 69%; z4.5 fused 85% missed vs echo 70%
- **E10**: 0 of 40 E10 rows meet 5.1, best z4.5_all4_phys_two_layer: 2.6 cm / 8% missed / 2% ghosts
- **D0**: modelled mission 4.44 to 5.17 s, under the 10 s of 8.1 (true-map path)
- **D1**: T4 stop distances within D0 + 20% and 33 m/s reached (perfect state, register R3)
- **D2**: 2 of 3 E6-path cases fail: e6_path__doors_3mps_21.10: contact (gap -0.011 m); e6_path__doors_5mps: contact (gap -0.003 m)
- **D3**: doors_3mps_21.10: zero-contact variants ['tilt_only', 'canted_15deg'], arrival not recorded per run; doors_5mps: zero-contact variants none, arrival not recorded per run
- **PEOPLE**: people2 at US_legal_EIRP-11dBm: S+E bp: z1.5 found 0/20, false alarms in 0/20 no-motion scans, 80 extra detections in breathing scans; z4.5 found 0/20, false alarms in 0/20 no-motion scans, 67 extra detections in breathing scans / S+E mirror: z1.5 found 20/20, false alarms in 0/20 no-motion scans, 11 extra detections in breathing scans; z4.5 found 20/20, false alarms in 1/20 no-motion scans, 21 extra detections in breathing scans / S+N bp: z1.5 found 97/100, false alarms in 3/100 no-motion scans, 16 extra detections in breathing scans; z4.5 found 0/100, false alarms in 7/100 no-motion scans, 465 extra detections in breathing scans / S+N mirror: z1.5 found 100/100, false alarms in 4/100 no-motion scans, 128 extra detections in breathing scans; z4.5 found 100/100, false alarms in 3/100 no-motion scans, 103 extra detections in breathing scans / all4 bp: z1.5 found 20/20, false alarms in 0/20 no-motion scans, 0 extra detections in breathing scans; z4.5 found 0/20, false alarms in 2/20 no-motion scans, 58 extra detections in breathing scans / all4 mirror: z1.5 found 20/20, false alarms in 2/20 no-motion scans, 24 extra detections in breathing scans; z4.5 found 20/20, false alarms in 2/20 no-motion scans, 104 extra detections in breathing scans
- **CHAIN**: result file malformed: KeyError 'estimated_state_flights'
<!-- status:end -->

## Four passed, eleven failed, one has no local result

**Passed (4).** E1: the simulated wall delays a pulse by the plan 5.3 amount and weakens it by the plan 5.2 amount, at 1 to 5 GHz (gprMax 2D). E2: a breathing rate of 0.2502 Hz was found where 0.25 Hz was injected, from a clean sinusoid on a box ([R15](realism-register.md#r15)). D0 and D1: the modelled mission time is under 10 s and the simulated stops end within the D0 prediction plus 20%. D0 times a path planned on the true building ([R18](realism-register.md#r18)); D1 feeds its controller the exact drone state ([R3](realism-register.md#r3)). These four check physics and vehicle numbers. None of them shows the system finding walls, people or a path by itself.

**Failed (11).** No map meets plan 5.1 (wall error under 30 cm, missed walls under 5%, ghosts under 10%). In E4, E7, E8 and E9, every stored variant misses 32% to 99% of wall length. The outer walls are found; the inner walls mostly are not (77% to 90% of inner wall missed in the layer-by-layer runs, 100% without them). E5 leaves two inner walls 40 and 45 cm off after starting near the true walls. E6 has no safe path on the rebuilt map; the stored path was planned on the true map ([R1](realism-register.md#r1)). D2 touches a wall at 3 and 5 m/s door speed on that path. D3 records contacts but not arrival, so no run can count as a success. E3 has no check that the patched data delay a pulse the way a wall does.

People (`results/people2/`, receiver noise at the US legal power level): the mirror image former finds the person within 0.5 m in 20 of 20 breathing scans on both floors. It fails the gate because it raises a false alarm in 1 of 20 no-motion scans on each floor. It also reports 26 (ground floor) and 21 (first floor) detections more than 0.5 m from the person across the 20 breathing scans; the gate does not count these, but a planner given them would fly to a person who is not there. Back-projection finds the first-floor person in 0 of 20 scans.

Chain (`results/chain/chain.json`, radio map to grid to planner to flight on an estimated state): its three maps score 7.3 to 9.1 cm wall error and 14% to 43% missed, so none meets 5.1. The planner refuses 5 of 6 times although a route exists on the true building, and the one route it finds (two trucks, unknown cells allowed at a cost) hits a wall in 3 of 3 flights.

**No local result (1).** E10 (walls imaged as mirrors) has results on the desktop but no copy in `results/e10/`. The chain run scores E10 ground-floor maps: the four-side map with cross-truck pairs misses 14% of wall, against 46% for the best E4 ground-floor map. Copying the E10 results here is the cheapest next step for this page.

**Unproven, even where a gate passes.** Every map result uses isotropic antennas, exact antenna positions and a perfect empty-ground reference, and the map data carry no receiver noise ([R8](realism-register.md#r8) to [R13](realism-register.md#r13)). D0, D2 and D3 plan in the true building, and D1 to D3 feed the controller the exact drone state. The chain run removes both of those for flight but copies the outer walls and doors from truth and assumes the estimator's error sizes ([R23](realism-register.md#r23), [R24](realism-register.md#r24)). No result yet carries the mission from radio to delivery.

## Caption check

`python3 tools/caption_check.py` compared numbers with units in `results/figures/captions*.md` and `sim/figs/*.py` against the generator constants and result files. The review's two mismatches (E4 figure said 1 to 5 GHz for 1 to 3 GHz data; drone figure said 21 cm for a 15 cm radius) are no longer in the files. The run at 21:40 checked 159 claims and found 0 mismatches. As a control, both review errors and one wrong E7 percentage were put into a copy of the files, and the check reported all three with file and line.
