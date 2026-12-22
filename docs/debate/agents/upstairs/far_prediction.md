# Hawk: what the G502 far scans should show (written before any far file was opened)

Written 2026-12-22 23:05. The west pole file appeared at 23:02:39 and was not read. All numbers CALCULATED from the plan
(sim/lab/upstairs_moves.py, straight lines, "first" = no other inner wall in front). They are ceilings for a scan, to be judged by Crane's frozen far rule.

G502, west and east only, front-to-back walls (axis y):
- Pole rows 2.3 and 2.8 m: 13.1 of 14.0 m seen first. g_y_street0 (x 13.37) 7.6 of 8.1 m, g_y_back0 (x 11.34) 3.2 of 3.4 m, g_y_step (x 8.75) 2.2 of 2.5 m (west only).
- Low rows 1.2 and 1.5 m (through the garden wall): 9.0 of 11.9 m. g_y_step drops to 1.0 of 2.5 m.
- Drone rows 4.5 and 6.0 m, upstairs: 21.2 of 33.0 m first, 9.9 m behind one wall. f_y_street0 5.4/5.8, street1 4.5/4.9, back0 3.6/3.8, bath0a 2.3/2.4, back2 3.1/5.6;
  f_y_street2 only 1.0 of 5.8 and f_y_back1 1.4 of 4.8. The 4.5 m row sits on the upstairs window sill (coated glass, 30 dB one way), so it sees less than 6.0 m.

My guess for what a first-wall rule will actually draw (GUESS, not calculated): pole 0.6 shown of the 14 m, low 0.4, drone upstairs 0.35.
Kill lines: (1) a low row shows more of these walls than the pole rows, or (2) a pole-row echo at g_y_street0 is missing in more than half its lanes from the east.
Either one means straight lines and one loss per wall are not how 20 m works, and the mission card below it is wrong.
