"""Reconciliation only. Restrict to unsealed wall material recipes."""
import os, sys, io, contextlib, runpy
import numpy as np
from astra_block import block
from astra_door import C, fields, H, roots_legendre
sys.path.insert(0,'sim')
def door():
    with contextlib.redirect_stdout(io.StringIO()):
        claude=runpy.run_path('sim/lab/claude_door_height.py')
    strip=claude['strip']
    f=claude['F']
    w=np.hanning(len(f))*np.sqrt(f)
    step=np.exp(-4j*np.pi/C*np.outer(f,np.arange(-.1,.5,.01)))
    z,weights=roots_legendre(160)
    def wave(a,b,h,R):
        x=(b-a)*z/2+(a+b)/2
        delta=(x-h)**2/(np.hypot(R,x-h)+R)
        return np.exp(4j*np.pi/C*np.outer(f,delta))@weights*(b-a)/2
    errs=[]
    for R in (29,36):
        for h in H:
            base=3.5 if h>=3.5 else 0
            a,b=[wave(left,2.96,h-base,R) for left in (2.1,0)]
            lev=lambda x:np.max(abs((x*w)@step))
            mine=20*np.log10(lev(b)/lev(a))
            other=20*np.log10(strip(base,base+2.96,h,R)/strip(base+2.1,base+2.96,h,R))
            errs.append(abs(mine-other))
            if h in (1.2,1.5,2.8,3.3,4.1,4.3,5.9):
                print('calculated R, h, my dip, Claude',R,h,round(mine,2),round(other,2))
    print('max difference dB',max(errs))
    assert max(errs)<.5
def walls(name):
    assert name in ['G501','G502','G503','G504']
    os.environ.update(VILLA=name,HARD='1')
    import hollow as other
    damp=other.V.HARD_INFO['damp_db']
    f=np.arange(10,97)*.05
    loss=np.zeros_like(f)
    error=0
    for kind in ['bnd','out']:
        L,p=other.draw(kind,name,damp)
        t=other.layers_many(L,1e9*f,p['period'],[0],6)[1][:,0]
        e=p['eps']*(1+1j*(p['loss']+p['extra']))
        pe=p['plaster_eps']*(1+1j*(.03+p['extra']))
        ours=np.array([block(u,6,e,p['period'],1-p['web']/p['period'],.2,p['shell'],p['plaster'],pe)[0] for u in f])
        error+=max(abs(40*np.log10(abs(ours/t))))
        loss-=40*np.log10(abs(ours))
    print(name,'calculated damp',damp,'max dB error bound',error)
    for lo,mid,hi in [(10,20,30),(32,64,96)]:
        x=loss[lo-10:hi-9]
        print('centre, median, energy loss dB',np.round([loss[mid-10],np.median(x),-10*np.log10(np.mean(10**(-x/10)))],2))
    assert error<1
if __name__=='__main__':
    if len(sys.argv)==1: door()
    else: walls(sys.argv[1])
