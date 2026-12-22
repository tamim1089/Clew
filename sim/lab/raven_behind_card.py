"""Raven: claude_far_card.py with the neighbours kept and a 7 m house across the street behind the man, placed so that its echo lands DEPTH m inside the front of the villa. Simulated, for the card.
  FB=20 STREET=1 ROWS="2.3,2.8" NEON_RAYS=8000000 python3 -u sim/lab/raven_behind_card.py G502 front 20 far20_street_fb20
FB = front to back of the antennas in dB (claude_far_card uses 40). STREET=0 is the control. The street house stands still when the man stands elsewhere (placed for a man at 20 m), so from 20.5 m its echo lands 1.0 m shallower. The villa's own house across a 9 to 15 m street is taken out: it would stand in front of a man at 20 m."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); s = open(os.path.join(HERE, "claude_far_card.py")).read()
def put(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
put('w["name"].startswith("plot_")', 'w["name"] not in ("behind_garden", "behind_house")')
put('case_name = "A_bnd"; print("kept outside:"', 'V.BEHIND.extend([dict(name="street_house", axis="x", at=round(-(2 * (20 + V.GAPS[os.environ["SIDE"]]) + float(os.environ.get("DEPTH_IN", "2.5"))), 3), a=-5.0, b=20.0, z=(0, 7.0), t=0.2, mat="hollow_block", doors=[], windows=[], grp="out", rc_s=[], rc_z=[])] * (os.environ.get("STREET", "1") == "1")); case_name = "A_bnd"; print("kept outside:"')
put('dist, 40.0,', 'dist, float(os.environ.get("FB", "20")),')
exec(compile(s, "raven_behind_card", "exec"), dict(__name__="__main__", __file__=os.path.join(HERE, "claude_far_card.py")))
