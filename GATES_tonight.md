# Gates: Clew open goals, 13 December 2026 (simulated)

OWNS: GATES_tonight.md, tools/verify_tonight.py, results/oneside/, sim/lab/, sim/walk.py, docs/research/

Scope: close the open people and furniture goals of docs/research/audit/GOALS.md (C2, C4, C5, B6, A9) on the Sionna villa with diffraction on, villa A for tuning and villa B held out. Each runnable gate reads one result file. Requirements live in tools/verify_tonight.py and were fixed before the runs.

- [ ] G0: this ledger states outcomes that can fail
  CHECK: node /home/hex/.claude/skills/unlazy/scripts/gate-lint.mjs GATES_tonight.md
  EXPECT: LINT OK

- [ ] G1: the checks reject the old people run that had 242 false blobs per scan
  CHECK: python3 tools/verify_tonight.py selftest
  EXPECT: selftest verified

- [ ] T1: under 1 false blob per scan, and at most 5% of empty scans raise an alarm
  CHECK: python3 tools/verify_tonight.py T1
  EXPECT: T1 verified

- [ ] T2: the standing person upstairs is found on the right floor in at least 10 of 12 scans
  CHECK: python3 tools/verify_tonight.py T2
  EXPECT: T2 verified

- [ ] T3: every person and the cat are classed right (human or animal) in at least 80% of the scans where found
  CHECK: python3 tools/verify_tonight.py T3
  EXPECT: T3 verified

- [ ] T4: the walking person is found in at least 10 of 12 scans
  CHECK: python3 tools/verify_tonight.py T4
  EXPECT: T4 verified

- [ ] T5: the lying person is placed on the right floor in at least 10 of 12 scans
  CHECK: python3 tools/verify_tonight.py T5
  EXPECT: T5 verified

- [ ] T6: knee rows keep ghosts under 0.30 at every knee height on A and held-out B, with at least 7 objects dotted
  CHECK: python3 tools/verify_tonight.py T6
  EXPECT: T6 verified

- [ ] T7: no line of the hardware spec is still marked pending
  CHECK: python3 tools/verify_tonight.py T7
  EXPECT: T7 verified

- [ ] T8: on point bodies, every person and the cat is found and its median estimated RCS is within 4 dB of its modelled RCS
  CHECK: python3 tools/verify_tonight.py T8
  EXPECT: T8 verified
