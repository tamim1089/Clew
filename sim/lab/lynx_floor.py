import sys; sys.argv=["x","none"]; sys.path[:0]=["sim/lab","sim"]
exec(open("sim/lab/lynx_walls.py").read())
import numpy as np
med=[]
orig=np.nanmedian
def peek(a,*k,**kw):
    r=orig(a,*k,**kw)
    if not k and not kw and np.ndim(a)==2: med.append(float(r))
    return r
for name,mod in (("clean",None),("0.3 deg per tone",lambda Hx,tx,rx,f,s:(Hx*np.exp(1j*np.radians(.3)*np.random.default_rng(1).standard_normal(len(f))),tx,rx,f))):
    med.clear(); np.nanmedian=peek; B=sides(mod); np.nanmedian=orig
    print(name, "floor (median dB, west, east):", [round(m,1) for m in med[-2:]], "strongest mark above floor:", round(float(np.nanmax(np.fmax(*B))),1))
