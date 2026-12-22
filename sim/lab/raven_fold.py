"""Raven: which outdoor echoes fold into the villa for tone steps 8, 3.7, 4 and 2.5 MHz. Calculated from G502's plot (sim/villa), nothing traced.
Level is against our house wall echo; an inner wall is about -21 dB. Flat wall: -20 log(r/F); behind the house: 25 dB two ways per block wall, two walls at least; behind the man: front to back 20 dB, twice."""
import numpy as np
c = 299792458.; views = {"west": (22.49, 15.0), "east": (22.08, 15.0), "front": (21.82, 11.43), "back": (23.54, 11.43)}
# (name, range from the man, level before spreading) ; r = range in metres
def things(v, F, deep):
    far = F + deep; side = dict(west=("next_e face", 41.64), east=("next_w face", 22.08 + 15 + 5.65), front=("next_b face", 39.10), back=None)[v]
    q = [("antenna leak and ground under the man", 0.0, +30, "leak"), ("ground under the man", 2.8, 0, "open"), ("far garden wall (behind our house)", far + dict(west=2.08, east=2.49, front=3.54, back=1.82)[v], -50, "shadow")]
    if side: q += [(side[0] + " (behind our house)", side[1], -50, "shadow"), ("same house, its far wall", side[1] + 10, -75, "shadow")]
    q += [("person or car in the open past our corner, 45 m", 45., 0, "open"), ("the same at 55 m", 55., 0, "open"), ("the same at 70 m", 70., 0, "open")]
    q += [("street house behind the man, 27 m", 27., -40, "behind"), ("house behind the man, 50 m", 50., -40, "behind"), ("house behind the man, 65 m", 65., -40, "behind")]
    return q
for df in (8e6, 4e6, 3.7e6, 2.5e6):
    W = c / (2 * df); n = int(round(3.2e9 / df)) + 1
    print(f"step {df / 1e6} MHz: repeats every {W:.1f} m, {n} tones, sweep {n * .1:.0f} ms at 100 us a tone (assumed), {(n - 1) / 400:.2f} x the 8 MHz time")
    for v, (F, deep) in views.items():
        for name, r, lv, kind in things(v, F, deep):
            d = r - F; dm = d % W
            if 0 <= dm <= deep and abs(dm - d) > 1:
                level = lv - (20 * np.log10(max(r, 1) / F) if kind != "leak" else 0)
                print(f"   {v:5s}: {name:48s} at {r:5.1f} m lands {dm:4.1f} m inside, {level:+.0f} dB" + (" (a leak: far louder than any wall)" if kind == "leak" else ""))
