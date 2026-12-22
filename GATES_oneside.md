# Gates: one-side Clew, 11 December 2026

OWNS: GATES_oneside.md, tools/verify_oneside.py, results/oneside/

Scope: milestones M0 to M7 of concepts_brief.md. Each runnable gate reads one file in results/oneside/ and is met only when the requirement written here holds. Do not edit a requirement to make a gate pass. All gates start unmet: nothing has been built.

- [ ] G0: this ledger states outcomes that can fail
  CHECK: node /home/hex/.claude/skills/unlazy/scripts/gate-lint.mjs GATES_oneside.md
  EXPECT: LINT OK

- [ ] G1: the gate checker rejects our old solid-slab wall and accepts the NIST values
  CHECK: python3 tools/verify_oneside.py selftest
  EXPECT: selftest ok

- [ ] M0-WALL: the simulated villa outer wall loses within 2 dB of the NIST 203 mm hollow block at 2, 3 and 5 GHz, one way
  CHECK: python3 tools/verify_oneside.py m0-wall
  EXPECT: M0-WALL verified

- [ ] M0-SCENE: the furnished villa scene has at least 12 furniture pieces, at least 2 people, a boundary wall, and runs a one-side scan
  CHECK: python3 tools/verify_oneside.py m0-scene
  EXPECT: M0-SCENE verified

- [ ] M1: a one-side walking-path baseline (not the old truck rows) records walls found, ghosts and wall error, with and without the boundary wall
  CHECK: python3 tools/verify_oneside.py m1
  EXPECT: M1 verified

- [ ] M1b: with 5 cm or more of gait sway, a window, a concrete column and the boundary wall in the scene, the wall-ruler path loses under 3 dB of image peak against the true path
  CHECK: python3 tools/verify_oneside.py m1b
  EXPECT: M1B verified

- [ ] M2: with edge diffraction on, ghosts stay under 10% and walls at right angles are found or implied in at least 50% of cases
  CHECK: python3 tools/verify_oneside.py m2
  EXPECT: M2 verified

- [ ] M3: on at least 20 held-out villas, at least 80% of wall shown, ghosts under 10%, facing-wall error under 5 cm, inferred walls right in at least 80%
  CHECK: python3 tools/verify_oneside.py m3
  EXPECT: M3 verified

- [ ] M4: people within 0.5 m in 95% of scans, human, animal or object right in 90%, false alarms in 5% of empty scans or fewer, floor right in 95%
  CHECK: python3 tools/verify_oneside.py m4
  EXPECT: M4 verified

- [ ] M5: objects of 0.5 m or more detected in 70%, metal flag right in 90%, class right in 60%
  CHECK: python3 tools/verify_oneside.py m5
  EXPECT: M5 verified

- [ ] M6: the live view updates within 2 s of each stretch (95th percentile) on a laptop GPU
  CHECK: python3 tools/verify_oneside.py m6
  EXPECT: M6 verified

- [ ] M6-LOOK: the live view screenshots at 1024 and 1366 px were judged by eye against the design rules and the findings written in results/oneside/m6_look.md
  MANUAL: no command can judge the screen; the evidence is the screenshots plus the written judgment

- [ ] M7: a person is found behind a real block wall with the bench radio, and the wall-echo phase noise is measured
  MANUAL: needs hardware and money; the author decides when to buy
