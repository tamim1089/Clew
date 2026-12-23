"""Can one antenna height cancel the ground across the whole band? Extra ground path 2*h_antenna*h_target/R, and how far its phase turns from 1.6 to 4.8 GHz. Calculated."""
R = 25.0
for h in (1.2, 2.3, 6.0):
    for t in (0.5, 1.0):
        d = 2 * h * t / R; print(f"antenna {h} m, target {t} m: extra path {d * 100:.0f} cm, phase turns {360 * 3.2e9 * d / 299792458:.0f} deg across the band")
