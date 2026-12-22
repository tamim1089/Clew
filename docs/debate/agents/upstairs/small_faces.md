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

## Results (03:52, all calculated, no card, stored G502 paths from 22.5 m)

Module: sim/small_faces.py. A mirror bounce on a face with a side under 1.5 w is multiplied by the Fresnel integral over
the face, and that face's edge paths beside the bounce are removed. Run it: python sim/small_faces.py.

Square plates against a physical optics sum (0.25 to 2.5 m, 20 m and 6 m, 1.6, 3.2 and 4.4 GHz):

| plate treated by | straight in front (line 1 dB) | 20 degrees off (line 3 dB) |
|---|---|---|
| the new factor | 0.1 dB | 0.1 dB |
| mirror plus edge paths, as before (large plates) | 1.4 dB, fails | 2.6 dB |

The fail is two of 48 straight-on points (2.50 m from 20 m at 3.2 GHz, 1.00 m from 6 m at 4.4 GHz, mirror point toward a
corner): mirror plus edge paths has no corner term. SMALL_FACES_W=3 gives those the factor too (0.8 and 1.3 dB, passes),
but then the G502 inner walls rise 1.8 and 2.2 dB, because room wall pieces are joined to other walls and are not free
plates. So the limit stays at 1.5, your figure. The 4 a^2 below comes from the two-opening calculation.

Two touches in one path (two openings, exact double integral, sim/lab/upstairs_two_faces.py): in a corner or on a step
(legs short, leg x wavelength under 4 a^2) the product of the two factors is 4 to 11 dB too weak, the smaller factor
alone is within 3.2 dB. The module uses the smaller one there and the product for faces far apart.
SMALL_FACES_CORNER=0 gives the product everywhere. This departs from "one factor per touch".

House paths, two runs (aimed 42 and unaimed 42):

- Outer wall, inner walls, and all walls, floors, ceilings and ground together: 0.00 dB.
- Edge paths left beside a direct mirror on the same small face: 0 (aimed 42).
- Furniture, change in the piece's own echo in the two runs:

| piece | dB |
|---|---|
| mirror_4, shoe cabinet, TV, bed_up_1, chairs, water heater_1, oven | 0 to -3.4 |
| mirror_7, duct branch_01, duct main_1, sofa_long, front door | 0 to -6 (front door -33 unaimed) |
| other doors, kitchen wall units, water heater_0, fridge | 0 to -15 (water heater_0 -34 unaimed) |
| stairs, AC units, duct main_0, duct branch_11, kitchen base | -11 to -32 |
| garden gate | -3 aimed, -26 unaimed |
| people: standing -2, lying -8, walking -15 and -29, standing up -29 | |
| desk upstairs (40 paths, on 5 cm faces) | -54 |
| pieces under -100 dB not named above (dining table, bed_up_2 and others) | 0 to -25 |

The three largest I opened (desk, duct underside, lying person) come from grazing faces (3 to 7 degrees) or 5 cm sides.

Limits: flat faces across x, y or z only; one factor at 3.2 GHz (single tones of a small plate up to 6 dB high at
1.6 GHz, range peak within 0.4 dB); where no mirror bounce exists the edge paths stay as short_edges.py leaves them; no independent
full-wave check; boxes are not real bodies, so the people numbers are for box people.

Lines for sim/walk_hollow.py, after short_edges.apply:

    import small_faces                                      # a mirror bounce on a face smaller than the zone is weaker than on a wall, SMALL_FACES=0 = the library's way
    a = small_faces.apply(a, inter, verts, valid, np.asarray([q[:3] for q in txw], float), np.asarray([q[:3] for q in rxw], float), scene_xml, list(objs), float(np.asarray(sc.frequency).ravel()[0]))

and in rim_marks():

    small_faces=int(bool("small_faces" in sys.modules and sys.modules["small_faces"].ON and sys.modules["small_faces"].COUNT["small"]))
