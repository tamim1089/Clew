"""surface_spray.py run twice in one process, strict then soft, computing the slow mirror maps once (they do not depend on the filters). Same output bytes as two runs. Simulated.
Usage: as surface_spray.py, with CASES and OUTTAG set; writes ..._cf0.3_rep.bin (strict) and ..._cf0.3.bin (soft)"""
import os
H = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(H, "surface_spray.py"); s = open(F).read(); a = "def mirror_map_cf("; assert s.count(a) == 1; MEMO = []
s = s.replace(a, "def _slow_map(").replace("\nREPEAT = os.environ", """
def mirror_map_cf(*q, **k):
    if FILL: MEMO.append(_slow_map(*q, **k)); return MEMO[-1]
    return MEMO.pop(0)


REPEAT = os.environ""", 1); C = compile(s, F, "exec")
for fill, env in ((True, dict(CF="0.3", REPEAT="1", VCONS="1", STRIP="1")), (False, dict(CF="0", REPEAT="0", VCONS="0", STRIP="0"))): os.environ.update(env); exec(C, dict(__name__="__main__", __file__=F, MEMO=MEMO, FILL=fill))
assert not MEMO
