Written 2026-12-22 08:23:25, before any scan with the corrected edges was home. Simulated.
Rule: rule_oldedges.pkl (4ca1f40401f645ca), fitted on 32 villas with OLD edges, without G104, G112, G113, G118, G303 to G306. Code in frozen1/: learn d4dff9a2ea2d0616, plan 1920bf0903f19d49, frozen 1046a0f21abd10e3. Chance limit 0.993 (the lowest limit with at most 1 % wrong on the left-out old scans).
1. G501 and G502: 0.60 of real metres shown (0.45 to 0.75), at most 3 % wrong, corridors of 0.95 to 1.7 m at most 0.1.
2. Rescans, share shown (old scans, left out: G104 0.74, G112 0.17, G113 1.00, G118 0.80, G303 0.66): each within 0.10 of its old value, on average 0.03 lower because of gaps at wall ends; together at most 2 % wrong.
3. Less wrong wall than version 3 with tidy on the same scans.
The rule is not for use whatever the outcome: it was fitted on old edges.
