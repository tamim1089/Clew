"""Wolf: person against cat by HEIGHT, from three antenna heights 20 m away. SIMULATED (card), nothing measured.
  python3 -u sim/lab/wolf_height_cat.py       card, after wolf_exact.py, under 10 min: writes results/neon/wolf_people/height_cat.txt
  python3 sim/lab/wolf_height_cat.py dry      laptop: straight paths, no walls, no ground, no trace
The part of the echo that changes (a 5 cm shift) is matched against every height at the true place on the floor plan (best case), with no noise (best case).
Mark, fixed before any run: read above 0.70 m = person. Pass: person above in 0.80 of cases AND cat below in 0.80, in both seeds. Cat on a table or a lying person is not tested:
their heights overlap, so a height rule cannot tell them apart."""
import os, sys, time, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import wolf_exact as X
ROWS, LIMIT, Z = "2.3,2.8,4.5", .70, np.arange(-.2, 2.21, .02)


def scores(y, ant, xy, z0, rows):
    """y[antenna position, tone]; positions ordered place by place, `rows` heights each. Rows of one place add as waves, places add as power."""
    pts = np.c_[np.full(len(Z), xy[0]), np.full(len(Z), xy[1]), z0 + Z]; r = np.linalg.norm(pts[:, None] - ant[None], axis=2)          # [z, antpos]
    h = np.exp(4j * np.pi * X.F[None, None] * r[..., None] / X.C0)          # conjugate of the there-and-back phase
    u = y / np.maximum(np.linalg.norm(y, axis=1)[:, None], 1e-30)
    c = (h * u[None]).sum(-1).reshape(len(Z), -1, rows)
    return (np.abs(c.sum(-1)) ** 2).sum(-1)


def heights(piece, fl, use):
    """[(who, height read)] for one traced piece; use = which of the row indices."""
    G, A, P = piece["G"], piece["A"], piece["P"]; nr = len(G) // 2; keep = [p * nr + r for p in (0, 1) for r in use]; out = []
    w = np.sqrt(np.array([q[2] for q in X.BODY]) * 10 ** (X.PERSON_DB / 10))[None, :, None, None]
    for spot, xy in enumerate(P):
        g = G[keep, spot * 10:spot * 10 + 5]          # first of the two positions: [antpos, part, move, tone]
        for m in (1, 2):          # shift along x, along y
            e = g ** 2; man = (e[:, :4] * w).sum(1); cat = e[:, 4]
            for who, v in (("person", man), ("cat", cat)):
                y = v[:, m] - v[:, 0]
                if np.abs(y).max() > 0: out.append((who, float(Z[np.argmax(scores(y, A[keep], xy, fl * X.F1, len(use)))])))
    return out


def table(tag, got, say):
    ok = True
    for who, good in (("person", lambda z: z > LIMIT), ("cat", lambda z: z <= LIMIT)):
        z = [h for w, h in got if w == who]; share = float(np.mean([good(h) for h in z])) if z else 0.0; ok &= share >= .8
        say(f"{tag} {who}: {share:.2f} of {len(z)} on the right side of {LIMIT} m, height read middle {np.median(z) if z else float('nan'):.2f} m, from {min(z, default=0):.2f} to {max(z, default=0):.2f} m")
    return ok


def main():
    os.makedirs(X.WORK, exist_ok=True); log = open(f"{X.M.WORK}/height_cat.txt", "w"); t0 = time.time()
    def say(x): print(x, flush=True); log.write(x + "\n"); log.flush()
    say("The 2.4 GHz strength test was run at 25 mW and 8 minutes per place. No power or time enters this one. SIMULATED, G501 and G503 ground floor (seen houses). Antennas 2.3, 2.8, 4.5 m, front and back, 20 m outside the garden wall. 6 bounces, no diffraction. True place given, no noise: a best case.")
    env = X.CUTS[0][1]; all3, all2 = {42: [], 43: []}, {42: [], 43: []}; last = 100.0
    for villa in ("G501", "G503"):
        got = []
        for seed in (42, 43):
            if time.time() - t0 + last > 570: say(f"NOT DONE for time: {villa} seed {seed}"); break
            t1 = time.time(); got.append(X.run_piece("height", seed, villa, 0, "1,4", ROWS, X.SPOTS[0], env, say)); last = time.time() - t1
        if len(got) < 2 or any(q is None for q in got): continue
        share, mid = X.gate(got[0]["G"], got[1]["G"]); say(f"{villa} GATE 1: {share:.2f} of tones within 1 dB (need 0.95): {'PASS' if share >= .95 else 'FAIL, houses left out of the sum'}")
        if share < .95: continue
        for seed, q in zip((42, 43), got):
            all3[seed] += heights(q, 0, (0, 1, 2)); all2[seed] += heights(q, 0, (0, 2))
    if not all3[42]: say("no house passed: no result"); return
    ok = [table(f"3 heights, seed {s}", all3[s], say) for s in (42, 43)]
    for s in (42, 43): table(f"2 heights 2.3 and 4.5 (not the mark), seed {s}", all2[s], say)
    say(f"MARK: {'PASS' if all(ok) else 'FAIL'} | {time.time() - t0:.0f} s")


def dry():
    """Straight paths only: does the matched filter give back the heights when nothing else is in the way?"""
    ant = np.array([(7.5, y, z) for y in (-22.0, 34.0) for z in (2.3, 2.8, 4.5)]); P = np.array([(3.0, 2.0), (12.0, 7.0), (6.0, 9.0)]); G = []
    for a in ant:
        row = []
        for x, y in P:
            for xx in (x, x + .35):
                for z in [q[1] for q in X.BODY] + [X.CAT_Z]:
                    d = np.array((xx, y, z)) - a; r = np.linalg.norm(d)
                    row.append(X.fields(np.array([X.C0 / X.M.FC / (4 * np.pi * r) * np.exp(-2j * np.pi * X.M.FC * r / X.C0)]), np.array([r / X.C0]), np.ones((1, 1)), np.linspace(1.6e9, 4.8e9, 17), (d / r)[None]))
        G.append(row)
    q = dict(G=np.array(G), A=ant, P=P)
    for use, tag in (((0, 1, 2), "3 heights, no walls, no ground"), ((0, 2), "2 heights")):
        table(tag, heights(q, 0, use), print)


if __name__ == "__main__":
    dry() if sys.argv[1:] == ["dry"] else main()
