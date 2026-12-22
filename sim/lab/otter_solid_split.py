import numpy as np
z=np.load("/tmp/claude-1000/s/314614984985/scratchpad/far/full/hollow_G502_hollow.npz")
db=lambda x:10*np.log10(np.mean(abs(x)**2))
for a in (0,10,20):
    j=a//2; r={k:{n:db(z[f"{k}{i}"][:,j]) for n,i in (("R",2),("T",3),("R0",4),("T0",5))} for k in ("out","in")}
    o,i=r["out"],r["in"]
    face=o["R"]-o["R0"]; inner=(i["R"]-i["R0"]); outT=2*(o["T"]-o["T0"]); inT=2*(i["T"]-i["T0"])
    print(f"{a} deg | hollow/solid: face {face:+.1f}, inner reflection {inner:+.1f}, outer wall two passages {outT:+.1f}, one inner wall two passages {inT:+.1f}")
    print(f"      solid minus hollow, against the face: wall behind the outer only {-(inner+outT-face):+.1f} dB, behind one inner too {-(inner+outT+inT-face):+.1f} dB; from the outer wall alone {-(outT-face):+.1f}, from inner reflection alone {-inner:+.1f}")
