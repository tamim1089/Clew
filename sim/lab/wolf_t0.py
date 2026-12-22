import time; t=time.time(); import numpy as np, torch
import wolf_base as WB; R4=WB.R4
H = WB.Lab("G501", 0, 32); Q=R4.Q; V3=R4.V3
print("vm", [l for l in open("/proc/self/status") if l.startswith(("VmSize","VmRSS"))]); print("setup", time.time()-t, "K", H.K, "V", H.V, "grid", H.nx, H.ny, "nfft", H.nfft, "P", H.P.round(2).tolist()); t=time.time()
rows = [len(H.f.I)]; print("paths", rows, "per place-spot", len(H.f.I)/32/16, H.f.np)
real, D, C, own = H.draw4(0, 2, 0); print("draw", time.time()-t); t=time.time()
f, info = H.find(D, C, 6.0, nmax=16); print("find", time.time()-t, len(f), H.P[real[:2]].tolist(), [x[:3] for x in f])
