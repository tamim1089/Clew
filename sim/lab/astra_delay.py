"""Calculated, plan-free outer wall excess apparent depth."""
from astra_rotation import H,DAMP,response,C
import numpy as np
def peak(x,f):
    grid=np.arange(-.10,1.301,.001)
    A=np.abs(np.exp(-4j*np.pi/C*np.outer(grid,f))@(x*np.blackman(len(x))))
    return grid[np.argmax(A)]
for name,damp in DAMP.items():
    L,p=H.draw('out',name,damp)
    full=sum(d for d,_ in L)
    for lo,hi in [(.5,1.5),(1.6,4.8)]:
        f=np.linspace(lo,hi,201)*1e9
        t=response(L,p,f,[0],6,False)[1,:,0]
        air=np.exp(4j*np.pi*f*full/C)
        assert abs(peak(air,f)-full)<.001
        d=peak(t*t,f)
        assert abs(d-full-peak(t*t/air,f))<.002
        print(name,lo,'calculated depth m, total / minus block / minus rendered / minus rendered and nominal .153+.15 corrections',
              np.round([d,d-.2,d-full,d-full-.303],4),flush=True)
