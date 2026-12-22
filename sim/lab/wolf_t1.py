import time; t=time.time(); import numpy as np, torch
import wolf_base as WB
def vm(tag): print(tag, f"{time.time()-t:.1f} s", [" ".join(l.split()[:2]) for l in open("/proc/self/status") if l.startswith(("VmSize","VmRSS"))], flush=True)
vm("import"); H = WB.Lab("G501", 0, 32); vm("setup")
rng=np.random.default_rng(0); b=H.make(rng,False); e=H.echo(0,b,4,[],rng); vm("one echo"); im=H.image(e,0); vm("one image"); H.one(im,0); vm("one evidence")
y=H.noise(H.K); vm("noise")
