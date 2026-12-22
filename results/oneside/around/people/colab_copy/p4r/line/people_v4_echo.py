"""Does a false mark move in step with a stronger mark? Repeats the saved people cases of people_v4_sum.py (same seeds, no new traces) and keeps the movement of every mark at every place. Simulated.
Each place is a separate recording with new movement, so the match is worked out per place: the largest |correlation| of the two movement curves for a shift up to 0.1 s, either sign, for the curve itself and (as a curve of twice the rate) its square.
Usage: VILLA=G501 FLOOR=0 T=120 PLACES=32 DRAWS=12 OUT3=file.jsonl python people_v4_echo.py     (SAME=1: every person breathes at 0.25 Hz, each with its own start)"""
import os, json, time
import people_v4_sum as S4, people_v4_run as R4
import numpy as np, torch
Q, V3, PA, E_ = R4.Q, R4.V3, R4.PA, os.environ.get
class Sim(R4.SimM if R4.MOVE == "measured" else R4.Sim):
    if E_("SAME"):
        def make(s, rng, cat):
            b = super().make(rng, cat); b["hz"] = b["hz"] if cat else .25; return b
def match(a, b, B, rate):
    """a, b: weights of the slow patterns. Returns match of the curves, and of b with the square of a."""
    x, y = a @ B, b @ B; n = len(x); f = np.fft.rfftfreq(n, 1 / rate); sh = np.linspace(-.1, .1, 9)
    def top(u, v):
        u, v = u - u.mean(), v - v.mean(); c = np.fft.rfft(u).conj() * np.fft.rfft(v); w = np.where((f > 0) & (f < rate / 2), 2., 1.); return float(max(abs((w * c * np.exp(2j * np.pi * f * d)).real.sum()) / n for d in sh) / (np.linalg.norm(u) * np.linalg.norm(v) + 1e-30))
    return top(x, y), top(x ** 2, y)
def main():
    t0 = time.time(); fl, n = int(E_("FLOOR", 0)), int(E_("PLACES", 32)); H = Sim(PA.NAME, fl, n)
    with open(os.environ["OUT3"], "w") as fh:
        for k in range(int(E_("START", 0)), int(E_("START", 0)) + int(E_("DRAWS", 12))):
            torch.manual_seed([501, 502].index(int(PA.NAME[1:])) * 10 ** 7 + fl * 10 ** 6 + int(Q.T) * 1000 + k + 2 * 10 ** 5); real, D, C, own = H.draw4(k, 3, 1); C0 = R4.Off(C); found, info = H.find(D, C, S4.LOW, nmax=16); pat = []
            for g in info:          # movement read again at the mark from the untouched pictures, the same way for every mark
                e = {}
                for i in range(V3.NS):
                    if g["ev"][i] > 2.5 or g["own"][i] > 12: q = H.local(torch.where(H.near[g["m"]], (C0[i][:, g["z"]].abs() ** 2).sum(0), torch.zeros(H.V, device=Q.dev)), g["m"]); e[i] = H.pattern(C0[i][:, g["z"], q], H.WL[int(np.argmin(abs(V3.RATES - g["rate"])))]).cpu().numpy()
                pat.append(e)
            pairs = [dict(a=x, b=y, m={i: [round(v, 3) for v in match(pat[x][i], pat[y][i], H.B, V3.RATE)] for i in pat[x] if i in pat[y]}) for x in range(len(info)) for y in range(len(info)) if x != y]
            fh.write(json.dumps(dict(status="simulated, before the edge repair", villa=PA.NAME, floor=fl, places=n, T=Q.T, draw=k, body=R4.BODY, move=R4.MOVE, post=[b.get('post', '') for b in H.bod[:3]], same=bool(E_("SAME")), people=H.P[real[:3]].round(2).tolist(), cat=H.P[real[3]].round(2).tolist(), own=own, found=found, info=[{q: g[q] for q in g if q not in ("ha", "hb", "lead")} for g in info], full=[{q: g[q] for q in ("ha", "hb", "lead")} for g in info], pairs=pairs)) + "\n"); fh.flush()
    print(f"# done {PA.NAME} {fl}: {time.time() - t0:.0f} s, most memory {torch.cuda.max_memory_reserved() / 2 ** 20 if torch.cuda.is_available() else 0:.0f} MiB", flush=True)
if __name__ == "__main__": main()
