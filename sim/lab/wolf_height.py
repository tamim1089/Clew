"""Wolf: height error from two antenna rows at the far stand, against depth into the house. CALCULATED geometry: error = distance x 1.41 x distance error / row gap; no walls, no bounces."""
for gap, name in ((.5, "one pole, rows 0.5 m apart"), (3.7, "pole and mast, rows 3.7 m apart, phase shared")):
    for sd in (.01, .047):
        print(name, f"| distance error {100 * sd:.1f} cm | height error m at 22, 28, 34 m:", " ".join(f"{R * 1.41 * sd / gap:.2f}" for R in (22, 28, 34)))
