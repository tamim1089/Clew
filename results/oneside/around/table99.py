"""One table: every part, its best frozen test number, and how far it is from 99 %. Simulated. Edit ROWS when a new frozen test is scored; usage: python3 results/oneside/around/table99.py
table99.py check <part>: prints REACHED only if every row of that part is at 99 % or more on at least 40 villas (field 5 starts with the number of villas)."""
# part, what, hits, of, test villas, where the numbers come from
ROWS = [("Walls, ground floor", "metres shown", 513, 631, "18 (G47 to G54, G111 to G120), version 3 with tidy", "v4/test/*.json, four_sides_2026-12-22.md"),
        ("Walls, ground floor", "drawn metres right", 571 - 47, 571, "the same 18", "the same"),
        ("Walls, upper floor", "metres shown", 291, 346, "10 (G111 to G120), up4", "docs/agents/2026-12-22/upper.md"),
        ("Walls, upper floor", "drawn metres right", 372 - 47, 372, "the same 10", "the same"),
        ("Doorways open", "found", 9, 25, "10 (G111 to G120), things4 rule 1", "things4/score1.txt"),
        ("Doorways shut", "found", 16, 38, "the same 10", "the same"),
        ("Furniture", "pieces found", 40, 86, "the same 10", "the same"),
        ("People", "found and called a person", 424, 540, "9 (G101 to G109), detector v3", "people/v3/G10?.people"),
        ("People", "houses without a false person", None, None, "57 to 64 false in 180 houses", "the same"),
        ("Cat", "houses where it is not called a person", 165, 180, "the same 9", "the same")]
if __name__ == "__main__":
    import sys
    if sys.argv[1:2] == ["check"]:
        R = [r for r in ROWS if r[0].lower().startswith(sys.argv[2].lower())]; ok = bool(R) and all(r[3] and r[2] / r[3] >= .99 and r[4].split()[0].isdigit() and int(r[4].split()[0]) >= 40 for r in R)
        print("REACHED" if ok else "NOT YET", [(r[1], round(100 * r[2] / r[3], 1) if r[3] else r[4]) for r in R]); sys.exit(not ok)
    print(f"{'part':22}{'what':42}{'now':>8}{'to 99 %':>10}   test villas")
    for p, w, h, n, v, src in ROWS: print(f"{p:22}{w:42}" + (f"{100 * h / n:7.1f}%{99 - 100 * h / n:9.1f} " if n else f"{'':>18}") + f"   {v}")
