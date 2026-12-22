import sys,copy; sys.path[:0]=["sim","sim/lab"]
import bare_house as B, villa as V
k=sys.argv[1]; B.strip(k=="errors")
for w in V.WALLS: print(w["name"],round(w["at"],3),round(w["a"],3),round(w["b"],3),w["windows"][:1],len(w["rc_s"]))
for w in V.BEHIND+[V.BOUNDARY]: print(w["name"],round(w["at"],3),w["windows"][:1])
print([(f["name"],[round(float(q),2) for q in f["box"]]) for f in V.FURNITURE]); print(V.HB_SIG,V.SLABS,V.STAIRS,len(V.PEOPLE),A if (A:=B.A.DEPTH) else 0,V.DIST)
import walk_hollow as K, os, tempfile; K.DATA=tempfile.mkdtemp(dir="/tmp/claude-1000/s/314614984985/scratchpad/walls"); x,o=K.build("A_bnd"); print(list(o))
