# Gates: Clew evidence, 10 December 2026

OWNS: GATES.md, tools/verify.py, tools/caption_check.py, docs/STATUS.md, docs/realism-register.md

Scope: every experiment has three separate outcomes. RAN means the result file and the script that made it exist. SCORED means the metric fields are present and numeric. PASSED means the plan's requirement is met, recomputed from the stored numbers. A PASSED gate that is unmet stays unmet until the result meets the requirement as written here; do not edit the requirement to make a gate pass. Gates for results other agents are still producing (the E10 local copy) are unmet until those files arrive. Current counts: `python3 tools/verify.py status`. What each result takes from the simulator for free: docs/realism-register.md.

- [x] G0: this ledger states outcomes that can fail
  CHECK: node /home/hex/.claude/skills/unlazy/scripts/gate-lint.mjs GATES.md
  EXPECT: LINT OK
  EVIDENCE: automatic-evidence=v1; definition-sha256=ec40e229cdbf559fcc4e03a069cc20940020f2524c40af98e5fcbe496b5cd781; exit=0; EXPECT=matched; output-sha256=48630b7361dd44ee870917b12c3d19b9d7bdea738aaca16bb04d4cab83b772d2; output-bytes=8; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [x] E1-RAN: E1 result file results/e1/summary.json exists, as does the script that makes it (python sim/e1_wall.py (desktop, gprMax))
  CHECK: python3 tools/verify.py e1 ran
  EXPECT: E1 RAN verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=811d6b99a56a316a5e0f3faafd86a28a27f00a44cfc964be1258f3e6865c362b; exit=0; EXPECT=matched; output-sha256=84dc4a9431d2e49096880a6be3953b91a2857d67868fdbaeae81cd6eb95afbc7; output-bytes=92; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [x] E1-SCORED: E1 result holds every metric field as a number
  CHECK: python3 tools/verify.py e1 scored
  EXPECT: E1 SCORED verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=a1ddedae737ebb9a8b69b9bea060ac686841548089ddcdbdf86b96cee85160d7; exit=0; EXPECT=matched; output-sha256=cc9c2e3b478896cc28da965cdba703b71c59c01de3cee361ea1b71dd84a46f5e; output-bytes=54; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [x] E1-PASSED: the measured wall shift is within 2 cm of plan 5.3 and the loss within 2 dB of plan 5.2 at every frequency from 1 to 5 GHz
  CHECK: python3 tools/verify.py e1 passed
  EXPECT: E1 PASSED verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=7436df955f6340b66188356bfb8d89821235e21dd406ba58075db300f68b5378; exit=0; EXPECT=matched; output-sha256=534628e7b7a4897b3625ebd8964345f3b2f039873c954983faf1f8dbafe501cb; output-bytes=87; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [x] E2-RAN: E2 result file results/e2/summary.json exists, as does the script that makes it (python sim/e2_breath.py (desktop, gprMax))
  CHECK: python3 tools/verify.py e2 ran
  EXPECT: E2 RAN verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=b362e87983afc38c4ff5b32ea494913ba2b19b27808c2f385bb91485a9270535; exit=0; EXPECT=matched; output-sha256=d7e06d05bceb8cd17212cef11853fc5878eb5645d0ab37afd3b743a397c6fa8a; output-bytes=94; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [x] E2-SCORED: E2 result holds every metric field as a number
  CHECK: python3 tools/verify.py e2 scored
  EXPECT: E2 SCORED verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=fe9125ce0ef8094fe53e30ef5acf8f44359775095bacd3bc5736f58f344fa18b; exit=0; EXPECT=matched; output-sha256=81e0d998e5ad487160c6812abdd9f23e43a23f6770edad319cad5c07a5949c16; output-bytes=54; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [x] E2-PASSED: the breathing rate found is within 0.03 Hz of the injected 0.25 Hz (plan 6)
  CHECK: python3 tools/verify.py e2 passed
  EXPECT: E2 PASSED verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=36f3be7985d83a2c80fea31bb53c3a5721f0b563641b91f37a92b71977d6f4ff; exit=0; EXPECT=matched; output-sha256=e241a70891013df7fcd0d2b86458d29458f2f22b3a56aec25b68c7677d19bce7; output-bytes=75; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [x] E3-RAN: E3 result file results/e3/gen_meta.json exists, as does the script that makes it (python sim/e3_scene.py (desktop, Sionna RT))
  CHECK: python3 tools/verify.py e3 ran
  EXPECT: E3 RAN verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=b186521baed4fe3a86b874929168ce85d9ff56bba635253702df7b66437ed12c; exit=0; EXPECT=matched; output-sha256=d5a6c01453416f3a72a1258f26203c50a6bd2960b1a63977448f44945ff65efc; output-bytes=97; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [x] E3-SCORED: E3 result holds every metric field as a number
  CHECK: python3 tools/verify.py e3 scored
  EXPECT: E3 SCORED verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=972673c5fa2cdfbf52dcd98c7f0112f99d424725e7e18b51f98ea4f4f3680aca; exit=0; EXPECT=matched; output-sha256=8d5f66b6f82a29db81dfa2c3dfdb135cf3ee525cb14692663fd7686d50e49e39; output-bytes=54; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [ ] E3-PASSED: a stored check shows the patched simulator delays a pulse through a 25 cm wall by the plan 5.3 amount, within 2 cm (raw Sionna does not count)
  CHECK: python3 tools/verify.py e3 passed
  EXPECT: E3 PASSED verified
  EVIDENCE: pending

- [x] E4-RAN: E4 result file results/e4/e4.json exists, as does the script that makes it (python sim/e4_image.py e4)
  CHECK: python3 tools/verify.py e4 ran
  EXPECT: E4 RAN verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=3c93c904edbd98717d127d09919101db2add72bbf9b1ffbc9c90e4c34c114a98; exit=0; EXPECT=matched; output-sha256=c1688050ab2c357aac2c0df39d8bb50db648651f64c3ae6f323b12568df1dd66; output-bytes=73; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [x] E4-SCORED: E4 result holds every metric field as a number
  CHECK: python3 tools/verify.py e4 scored
  EXPECT: E4 SCORED verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=df71212b061bf471ca5143cbeadc243d3d4b6fb8ed3986ee08daee692c1048ef; exit=0; EXPECT=matched; output-sha256=efe5de2a527f863b5c87dea37e36b6791bc9bb430426c79c9025dcff9aee18bb; output-bytes=54; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [ ] E4-PASSED: one imaging variant meets plan 5.1 on both floors: wall error under 30 cm, missed walls under 5%, ghosts under 10%, recomputed from the stored numbers and agreeing with meets_5_1
  CHECK: python3 tools/verify.py e4 passed
  EXPECT: E4 PASSED verified
  EVIDENCE: pending

- [x] E5-RAN: E5 result file results/e5/e5.json exists, as does the script that makes it (python sim/e5_fit.py)
  CHECK: python3 tools/verify.py e5 ran
  EXPECT: E5 RAN verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=49cfc5871d957bcdc3d09ee7b92351ae8c70986d02e56ea8c1fc10893dc4365c; exit=0; EXPECT=matched; output-sha256=2f99b64caa766058ca6d801e9c66d995fe3e18ff75a625511fef5b5cbfeb518b; output-bytes=68; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [x] E5-SCORED: E5 result holds every metric field as a number
  CHECK: python3 tools/verify.py e5 scored
  EXPECT: E5 SCORED verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=eda46bc522d55a077143e9bf4a9a140f3d37fd4d63f6adc1cc317c20a3f0bc31; exit=0; EXPECT=matched; output-sha256=b8a4e27d25fa104ed62127c24efa7ca1f22e9d7efbb1c9947d1291b4d307d501; output-bytes=54; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [ ] E5-PASSED: after the fit every inner wall is within 30 cm of truth (plan 5.1) and no wall ends worse than it started
  CHECK: python3 tools/verify.py e5 passed
  EXPECT: E5 PASSED verified
  EVIDENCE: pending

- [x] E6-RAN: E6 result file results/e6/path.json exists, as does the script that makes it (python sim/e6_path.py)
  CHECK: python3 tools/verify.py e6 ran
  EXPECT: E6 RAN verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=5aeab86039b71e8788447ac3c281624bd0512cb498ff5a6d4f7db39db0f16610; exit=0; EXPECT=matched; output-sha256=c7c65f444c49e16228169b4573ea24faa45e94416cb1606aeecda7b6bf3316bd; output-bytes=71; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [x] E6-SCORED: E6 result holds every metric field as a number and its stored wall gap matches an independent recompute within 3 cm
  CHECK: python3 tools/verify.py e6 scored
  EXPECT: E6 SCORED verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=fa7e740d2f887dec3b2095e57559843ff817f26a1e6c60a3172d5c227ba76817; exit=0; EXPECT=matched; output-sha256=39d26c9b0c7a4b266b14feea3dce01f12b2bb95517ebcf7d4e33af3b97eaa071; output-bytes=54; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [ ] E6-PASSED: the chosen path was planned on the rebuilt map, does not cross a true wall, and keeps at least the 0.15 m drone radius from every true wall
  CHECK: python3 tools/verify.py e6 passed
  EXPECT: E6 PASSED verified
  EVIDENCE: pending

- [x] E7-RAN: E7 result file results/e7/e7.json exists, as does the script that makes it (python sim/e4_image.py e7)
  CHECK: python3 tools/verify.py e7 ran
  EXPECT: E7 RAN verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=344556118ceab2bd10a839ce8ba558cb8fbf3b7791a09083f62650f784f25bc7; exit=0; EXPECT=matched; output-sha256=95cfb737ec0620abd908f9cce4af979c96df3d66b943c6b0abc599371989956f; output-bytes=73; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [x] E7-SCORED: E7 result holds every metric field as a number
  CHECK: python3 tools/verify.py e7 scored
  EXPECT: E7 SCORED verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=9071871a26d4187273f72921ad65a7c933f9cfff2002d6921e2d5e1b89ad0139; exit=0; EXPECT=matched; output-sha256=08ef4c25c1931602c943dcceff663867cfcd751a470b6071a4bac0b950154530; output-bytes=54; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [ ] E7-PASSED: one side combination meets plan 5.1 on both floors
  CHECK: python3 tools/verify.py e7 passed
  EXPECT: E7 PASSED verified
  EVIDENCE: pending

- [x] E8-RAN: E8 result file results/e8/e8.json exists, as does the script that makes it (python sim/e4_image.py e8)
  CHECK: python3 tools/verify.py e8 ran
  EXPECT: E8 RAN verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=b024dc179c40490fe8c37b3d2ad4be4077c27603f27a057a99c506f9009880b6; exit=0; EXPECT=matched; output-sha256=860347ca6ecacfd9b6fb59ae97bbd7ed5341a8694a5ce94b7a66eebcf2dd05e3; output-bytes=73; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [x] E8-SCORED: E8 result holds every metric field as a number
  CHECK: python3 tools/verify.py e8 scored
  EXPECT: E8 SCORED verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=167a54100e2f1578cfb77564c6a43e9404bd4853befe236013c52a7ccfa9c84b; exit=0; EXPECT=matched; output-sha256=c273656c12643e0c5084774dd5c8d6358271fafc76d7b1d12cdbd3e009759ae7; output-bytes=54; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [ ] E8-PASSED: at least one clock setting meets plan 5.1 in every random draw
  CHECK: python3 tools/verify.py e8 passed
  EXPECT: E8 PASSED verified
  EVIDENCE: pending

- [x] E9-RAN: E9 result file results/e9/e9.json exists, as does the script that makes it (python sim/e4_image.py e9)
  CHECK: python3 tools/verify.py e9 ran
  EXPECT: E9 RAN verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=b5cf32a30f2374de58608218808ffc2b4e1e5433f4b5d0a44c1d1f028dab1d4e; exit=0; EXPECT=matched; output-sha256=77f67bb544eeca78f0445029cbf13a8675d05a46f0a697f70a50e042dbc8ea28; output-bytes=73; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [x] E9-SCORED: E9 result holds every metric field as a number
  CHECK: python3 tools/verify.py e9 scored
  EXPECT: E9 SCORED verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=a9d05ad4c6493a133fbbffd760b317dc5e37b22bdfd4e940e32ccdc38ebc64be; exit=0; EXPECT=matched; output-sha256=dcddeeea6fb5acaa90a9bfafbba091b6cac581d903c9d673287eda301eb19934; output-bytes=54; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [ ] E9-PASSED: the fused shadow-plus-echo map meets plan 5.1 on both floors
  CHECK: python3 tools/verify.py e9 passed
  EXPECT: E9 PASSED verified
  EVIDENCE: pending

- [x] E10-RAN: E10 result file results/e10/e10.json (or ~/clew/e4D/e10.json) plus e10_sides.json exists, as does the script that makes it (python sim/e10_specular.py run; ... sides)
  CHECK: python3 tools/verify.py e10 ran
  EXPECT: E10 RAN verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=cbe0ef13977428bc3fc66cbbd649f0b2dee9473b804e1321262f62ec9d5cabb1; exit=0; EXPECT=matched; output-sha256=070e1dc6e8a478daf1c2d3d6ac1ac10db1153cfe2251067289879bd04b42bce4; output-bytes=92; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [x] E10-SCORED: E10 result holds every metric field as a number
  CHECK: python3 tools/verify.py e10 scored
  EXPECT: E10 SCORED verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=db096109fa07dd51450d36e749c1ce2241f08bc58c77b8854e864cae6a9ef03a; exit=0; EXPECT=matched; output-sha256=f7988a26579eb015dedec604b6742ea1ffef9abf9522fdc0fa4d5fe03f749b8e; output-bytes=55; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [ ] E10-PASSED: one mirror-imaging variant meets plan 5.1 on both floors
  CHECK: python3 tools/verify.py e10 passed
  EXPECT: E10 PASSED verified
  EVIDENCE: pending

- [x] D0-RAN: D0 result file results/drone/d0.json exists, as does the script that makes it (cd drone && python3 d0.py)
  CHECK: python3 tools/verify.py d0 ran
  EXPECT: D0 RAN verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=d732048b9780fbd613f901ca585ade8332e357581a07869f8a428ca5b93d10ed; exit=0; EXPECT=matched; output-sha256=06f2276a200c24569b56119a2aec2eab03e0cda3b5e3b67905890ca8a339d3d8; output-bytes=76; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [x] D0-SCORED: D0 result holds every metric field as a number
  CHECK: python3 tools/verify.py d0 scored
  EXPECT: D0 SCORED verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=a2ad01590e9f4661fecb5d9516d5306efbbf9e06378c5bee821edacf760c3580; exit=0; EXPECT=matched; output-sha256=bf1d8c435af45c31efb6eeaab8827919948690bdad1e1771f4e26ff6090d797c; output-bytes=54; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [x] D0-PASSED: the modelled mission time is under the 10 s of plan 8.1 for both vehicles and every door speed
  CHECK: python3 tools/verify.py d0 passed
  EXPECT: D0 PASSED verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=71ed583f36c132b9a4662d7f5eda5e0102016ff97311b0845c81de0383f9b130; exit=0; EXPECT=matched; output-sha256=c87cb0089217e1db3709eb18917faeeb9ee760e0fbb107cd9b0dc3f52ebac263; output-bytes=91; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [x] D1-RAN: D1 result file results/drone/d1.json exists, as does the script that makes it (cd drone && python3 d1.py)
  CHECK: python3 tools/verify.py d1 ran
  EXPECT: D1 RAN verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=6002440965266e6500bc2917ae64fc0cbb25c8f94ae6c63fd20c63ce3866389b; exit=0; EXPECT=matched; output-sha256=598744b0ab7180fd2b1e8a16505efc6ac2e771fba9779044c71ee864fec89235; output-bytes=76; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [x] D1-SCORED: D1 result holds every metric field as a number
  CHECK: python3 tools/verify.py d1 scored
  EXPECT: D1 SCORED verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=8d020430fa794289d6eb87a24dbc83a646503e10660f466d8d66f260bd0602f3; exit=0; EXPECT=matched; output-sha256=e9c57e07c41cbffc5a11138453481b4bd8a219a657c5fc10be13d406057fa7f2; output-bytes=54; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [x] D1-PASSED: every simulated stop ends within the D0 prediction plus 20% (plan 8.12 T4) and the dash reaches 33 m/s
  CHECK: python3 tools/verify.py d1 passed
  EXPECT: D1 PASSED verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=59e522a038cac4ef9a4455373203cc645e00f4ac1ed83c93024b7599c9b6cf26; exit=0; EXPECT=matched; output-sha256=4fc77a573aec325359d7983391f092ac75287f09e22ed4f0bb89d4054725cccf; output-bytes=102; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [x] D2-RAN: D2 result file results/drone/d2.json exists, as does the script that makes it (cd drone && python3 d2.py)
  CHECK: python3 tools/verify.py d2 ran
  EXPECT: D2 RAN verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=6cd69dec1f3624e3ded86feb687d859cb3081f3719d9fad2c2092c1177598779; exit=0; EXPECT=matched; output-sha256=71f080dead84fa6ad5250de76e2197da4f3310ff946abae957bbeb18f32bf5d2; output-bytes=76; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [x] D2-SCORED: D2 result holds every metric field as a number
  CHECK: python3 tools/verify.py d2 scored
  EXPECT: D2 SCORED verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=8d182413165c1d0bda6936139348b42a9786f7deb2ff18acec1fe2ffe8175a98; exit=0; EXPECT=matched; output-sha256=d849184880176dfc17687f77395671e15a9c3b6673ea051b6daa28fe8cc597aa; output-bytes=54; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [ ] D2-PASSED: every door-speed case flown on the E6 path arrives (within 0.3 m of the goal, under 2 m/s) with no wall contact
  CHECK: python3 tools/verify.py d2 passed
  EXPECT: D2 PASSED verified
  EVIDENCE: pending

- [x] D3-RAN: D3 result file results/drone/d3.json exists, as does the script that makes it (cd drone && python3 d3.py)
  CHECK: python3 tools/verify.py d3 ran
  EXPECT: D3 RAN verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=ed9ccadb7625de3ebad9e1925ba55713a2f1f19124b6baf3ab79d9eae9818a4c; exit=0; EXPECT=matched; output-sha256=2b6d2d54f7014c85eae2d5ad882a3aa66d3bc611bbfd8da1a7b462b64bc6d8aa; output-bytes=76; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [x] D3-SCORED: D3 result holds every metric field as a number
  CHECK: python3 tools/verify.py d3 scored
  EXPECT: D3 SCORED verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=8ff230a765f9994e9a90895919ddcf481c4f973ef40ca488a52b6de4914465df; exit=0; EXPECT=matched; output-sha256=f224a7a2ef6b7c9e6edb26def0cf963329803f30085093e572a5b30af2d40c3d; output-bytes=54; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [ ] D3-PASSED: at every door speed, one dodging vehicle has zero contacts in all runs with the wall moved 30 cm and every run records arrival (plan 8.12 T7)
  CHECK: python3 tools/verify.py d3 passed
  EXPECT: D3 PASSED verified
  EVIDENCE: pending

- [x] PEOPLE-RAN: PEOPLE result file results/people2/people2.json exists, as does the script that makes it (python sim/people2.py run S+N S+E all4)
  CHECK: python3 tools/verify.py people ran
  EXPECT: PEOPLE RAN verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=383bd3d52522626d699a3b27dcdfa133db976297e2f8aa4f82e176a638a3ad29; exit=0; EXPECT=matched; output-sha256=a3b0721b788f9307c2abaf6035763e6f65e168c3e52ab206cb8d3d5973c3549f; output-bytes=100; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [x] PEOPLE-SCORED: PEOPLE result holds every metric field as a number
  CHECK: python3 tools/verify.py people scored
  EXPECT: PEOPLE SCORED verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=a7e2ea0c43326a83f5f65242809b6634d091ed130bee71228d5806811517f9b7; exit=0; EXPECT=matched; output-sha256=f364c2a688f5cf0b571e89ead9bdac0f90125b0bd5cc56a744cec267114fa625; output-bytes=58; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [ ] PEOPLE-PASSED: in results/people2/people2.json, at the noise level sim/people2.py calls primary, one layout and one image former find the person within 0.5 m in every breathing scan on both floors and report nothing in every no-motion scan (the empty case for a change detector), recomputed from the raw detections
  CHECK: python3 tools/verify.py people passed
  EXPECT: PEOPLE PASSED verified
  EVIDENCE: pending

- [x] CHAIN-RAN: CHAIN result file results/chain/chain.json exists, as does the script that makes it (python3 sim/chain.py run)
  CHECK: python3 tools/verify.py chain ran
  EXPECT: CHAIN RAN verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=9afce6343c85566b590435c535df9d25cefeeb57cba3db50dbd738193cf9e7ba; exit=0; EXPECT=matched; output-sha256=5bfa05003c5c41110c82cc1e188113ece2a6847e931a8ac8d9d0650e890ee91c; output-bytes=81; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [x] CHAIN-SCORED: CHAIN result holds every metric field as a number
  CHECK: python3 tools/verify.py chain scored
  EXPECT: CHAIN SCORED verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=c6cd582ac5d8b92de4302141deec19f4f9cfdfcd1d9f27a8d4464a7fc299eee3; exit=0; EXPECT=matched; output-sha256=909c96f0a3fd02ccdcc5ed3e6bfe0e5dc3fe47cb2a6210cd02a35c039c1180e2; output-bytes=57; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [ ] CHAIN-PASSED: in results/chain/chain.json one map variant gets a route from the planner and every estimated-state flight on it succeeds by the chain's own rule (within 0.5 m of the person, under 2 m/s, no contact), and no truth_inputs are listed
  CHECK: python3 tools/verify.py chain passed
  EXPECT: CHAIN PASSED verified
  EVIDENCE: pending

- [x] PLAN: plan section 10 cell rule is fixed and section 20 has a log entry for E1 to E9 and D0 to D3
  CHECK: python3 tools/verify.py plan
  EXPECT: PLAN verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=aad0e105bfa4a4f2bb225efa91c426c2c315e6d27e9feaaad71aa414952daa57; exit=0; EXPECT=matched; output-sha256=678970a430e2bb3e5ca2a7e6d60306ebd8a20ed994a0f4cd43d89d1dff1a50da; output-bytes=14; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries

- [x] CAPTIONS: no figure caption or title states a number that disagrees with its generator constant
  CHECK: python3 tools/caption_check.py
  EXPECT: CAPTIONS verified
  EVIDENCE: automatic-evidence=v1; definition-sha256=6ed4fa14813ef6b9f67a7616e68600b959677aef28d57d36d334fb2475f30f15; exit=0; EXPECT=matched; output-sha256=ed545d60b2e83eeba153242f833ad052afb661b89c25c133e6456a3a827fed4f; output-bytes=534; shell=/bin/sh; cwd=/home/hex/Clew; path=3cee75b6c8d7/27 entries
