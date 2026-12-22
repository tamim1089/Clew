# Mirror bounces on small faces: sim/small_faces.py (Hawk)

## Prediction (written 00:22, before any number)

1. The factor matches a physical optics sum within 0.3 dB for 0.25, 0.5, 1 and 2 m squares, straight on and 30 degrees
   off, also when the tilt points at a corner.
2. On the stored G502 paths the outer and inner walls change by 0.0 dB. What changes by more than 3 dB is furniture and
   stair steps with faces under 1 m, and some of it by more than 10 dB.
3. The gate face (4.8 x 1.9 m) is not touched.

## Pass line (written 03:44, before any run; after a usage-limit stop from 00:22 to 03:42)

- Square plates 0.25, 0.5, 1.0 and 2.5 m, seen from 20 m and 6 m, at 1.6, 3.2 and 4.4 GHz, against a physical optics
  sum: within 1 dB with the antenna straight in front, within 3 dB at 20 degrees off. The model is judged as the scan
  chain builds it: mirror times the factor on a small face, else mirror plus edge paths scaled by short_edges.py.
- Stored G502 paths: the outer wall changes by under 1 dB.
