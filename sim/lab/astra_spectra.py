"""Calculated simultaneous wall and multiple, using block transfer shapes, no house scans."""
from astra_rotation import DAMP,H,response,C
import numpy as np
def shapes(name,f,N):
    def slab(key):
        L,p=H.draw(key,name,DAMP[name])
        r,t=response(L,p,f,[0],N,False)[:,:,0]
        return r,t*np.exp(-2j*np.pi*f*sum(d for d,_ in L)/C)
    rg,g=slab('bnd')
    rf,t=slab('out')
    ri,u=slab('in')
    w=np.blackman(len(f))*g*g
    # Ignore unknown absolute amplitudes and linear phase from air travel.
    first=w*t*t*ri
    items={'garden':(w*rf*rf*rg,first),
           'inner':(first*ri*rf,first*u*u)}
    return {k:np.stack([x/np.linalg.norm(x) for x in a],axis=1) for k,a in items.items()}
def stats(s,reference,f):
    d=np.linspace(-.5,.5,1001)
    rho=abs(np.exp(-4j*np.pi/C*np.outer(d,f))@(s[:,0].conj()*s[:,1]))
    retained=10*np.log10(max(1e-16,1-rho.max()**2))
    # Fit nuisance and wall jointly. True wall amplitude=1 and ghost=sqrt(10).
    a,b=abs((np.linalg.pinv(reference)@s)[1])
    leak=a*np.sqrt(10)
    bounds=20*np.log10([max(abs(b-leak),1e-16),b+leak])
    return [rho.max(),d[rho.argmax()],retained,leak,*bounds]
if __name__=='__main__':
    print('calculated GHz name repeat | max correlation, offset m, energy left dB | transferred leakage, worst wall gain range dB')
    for lo,hi in [(.5,1.5),(1.6,4.8)]:
        f=np.linspace(lo,hi,161)*1e9
        for name in DAMP:
            S=shapes(name,f,6)
            if name=='G501':ref=S
            for k in S:
                print(lo,name,k,*np.round(stats(S[k],ref[k],f),3),flush=True)
