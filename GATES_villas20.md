# Gates: 20 unseen villas and the side-wall rerun

OWNS: docs/research/one-side/villas20_2026-12-16.md, docs/research/one-side/corner_pole_2026-12-16.md, results/oneside/villas20/**, results/oneside/corner_pole/**, tools/verify_villas20.py

Scope: score the frozen wall map on 20 generated villas it has never seen, with and without wrong wall values, and rerun the side-wall corner test with the repaired simulator. Every number is simulated.

- [ ] V1: All 20 unseen villas have a score from split files, and the saved scores agree with their own wall-by-wall detail
  CHECK: .venv/bin/python tools/verify_villas20.py complete
  EXPECT: VILLAS20 COMPLETE
  EVIDENCE: pending

- [ ] V2: At least 80% of street-facing wall shown in at least 16 of the 20 unseen villas
  CHECK: .venv/bin/python tools/verify_villas20.py facing
  EXPECT: FACING WALLS PASS
  EVIDENCE: pending

- [ ] V3: Ghost share under 10% in at least 16 of the 20 unseen villas
  CHECK: .venv/bin/python tools/verify_villas20.py ghosts
  EXPECT: GHOSTS PASS
  EVIDENCE: pending

- [ ] V4: Gate M3 in full: 80% of all wall shown, side walls included, on the mean of the 20 villas
  CHECK: .venv/bin/python tools/verify_villas20.py allwall
  EXPECT: ALL WALL PASS
  EVIDENCE: pending

- [ ] V5: With wall values wrong by up to 2 cm and 15%, the mean street-facing share shown drops by less than 0.10
  CHECK: .venv/bin/python tools/verify_villas20.py wrongwalls
  EXPECT: WRONG WALLS PASS
  EVIDENCE: pending

- [ ] V6: Side walls from pole corner echoes: more than half found and less than half false on villas A and B
  CHECK: .venv/bin/python tools/verify_villas20.py corners
  EXPECT: CORNERS PASS
  EVIDENCE: pending
