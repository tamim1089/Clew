# Length factor for short edges, checked without Claude's code (Hawk)

## Prediction (written 00:15, from theory, before any number below was computed)

1. 6 cm strip end, 22.5 m, 1.6 to 4.8 GHz: physical optics gives 24 to 29 dB under the endless edge, and endless x L/w
   is within 1 dB of it at every frequency.
2. 0.9 m door head and 0.5 m cabinet edge: within 1 dB while the edge point is mid-edge; off by 3 to 6 dB when it is at
   an end of the edge.
3. Worse or unfixed: mirror bounces on small faces (a 0.5 m square is about 12 dB too strong and no edge factor
   touches it).

## Result (00:17, calculated, script `sim/lab/upstairs_short_edges.py`, under 1 s)

One antenna 22.5 m from the edge, 1.6 to 4.8 GHz. Physical optics is a direct sum over a flat plate with exact
distances. It tests how the echo depends on the edge length, not the tracer's edge coefficient.

### (1) 6 cm x 2 m strip seen past its end: the factor matches

| GHz | 1.6 | 2.4 | 3.2 | 4.0 | 4.8 |
|---|---|---|---|---|---|
| physical optics, dB under the endless edge | 27.7 | 25.9 | 24.7 | 23.7 | 22.9 |
| L / w, dB | 27.7 | 25.9 | 24.7 | 23.7 | 22.9 |

Same at 17 and 40 degrees off the plate. One factor taken at 3.2 GHz is off 3.0 dB at the band ends and 0.1 dB at the
range-profile peak. Gate corner: s1 = s2 = 29.3 m, sin beta 0.957, w 1.22 m, so -26.2 dB. That puts it 34 to 39 dB
under the face echo, below the loudest other echo (26 dB under).

### (2) L close to w: fine mid-edge, too strong at an end

| dB against the endless edge (range-profile peak) | mid-edge | quarter from end | at an end | 25 cm past the end |
|---|---|---|---|---|
| door head 0.9 m, physical optics | -1.4 | -1.9 | -3.6 | -7.1 |
| its L / w factor, error | +0.2 | +0.8 | +2.5 | no path |
| cabinet 0.5 m, physical optics | -6.4 | -6.4 | -6.6 | -7.2 |
| its L / w factor, error | +0.1 | +0.2 | +0.3 | no path |
| wall end 2.5 m, physical optics | -0.6 | +0.4 | -6.0 | -8.9 |
| its factor (1), error | +0.6 | -0.4 | +6.0 | no path |

Better factor, same cost, 0.0 dB off in every cell including past the end. With a and b the signed distances along the
edge from the tracer's edge point to the two ends, w = sqrt(lambda s1 s2 / (s1 + s2)) / sin beta:

    S0, C0 = scipy.special.fresnel(sqrt(2) * a / w);  S1, C1 = scipy.special.fresnel(sqrt(2) * b / w)
    factor = ((C1 - C0) - 1j * (S1 - S0)) / (1 - 1j)       # complex; multiply the path by it

### (3) What the factor leaves wrong: mirror bounces on small faces

Error at 3.2 GHz with the mirror point on the middle of a square face (tracer adds mirror and edges):

| face | true, dB under a big wall | tracer as is | edges scaled by L / w | mirror scaled both ways, its edges dropped |
|---|---|---|---|---|
| 0.25 m | -24.5 | 22 dB too strong | 20 too strong | exact |
| 0.5 m | -12.5 | 9 too strong | 6 too strong | exact |
| 1.0 m | -0.9 | 2 too strong | 2 too strong | exact |

- "Mirror scaled both ways" is factor(a side) x factor(b side) on the mirror path; for these it is the true value
  (checked by physical optics, same numbers).
- On six rectangles from 6 cm to 2.1 m, in 2 cm steps over and around each, edge scaling alone was at no mirror point on
  the face worse than no scaling by over 0.05 of a big wall's echo. It can be applied now; it is only incomplete.
- Where the edge point falls outside an edge the tracer returns no path, and no factor creates one. A short edge is then
  seen by too few receivers.

## Prediction against result

1. Pass: 22.9 to 27.7 dB under, L / w within 0.1 dB. (Predicted 24 to 29.)
2. Partly: at an end the door head is off 2.5 dB and the cabinet 0.3 dB, under the 3 to 6 I said. The wall end is 6 dB.
3. Partly: 0.5 m square is 9 dB too strong as traced, not 12, and 6 dB with scaled edges.
