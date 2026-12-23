"""Calculated normal-incidence primary and secondary pulse from symmetric blocks."""
import numpy as np
from astra_rotation import response, H, DAMP, C
import sys
def peak(x,f):
    w=np.blackman(len(x))
    p=np.fft.fft(x*w,32768)
    d=np.fft.fftfreq(len(p),d=f[1]-f[0])*C/2
    keep=abs(d)<2
    j=np.argmax(abs(p)*keep)
    b=abs(np.sum(x*w*np.exp(-4j*np.pi*d[j]*f/C)))
    assert abs(20*np.log10(b/abs(p[j])))<.05
    return d[j],20*np.log10(b/w.sum())
def report(name,order,lo=.5,hi=1.5):
    f=np.linspace(lo,hi,201)*1e9
    def wall(k):
        L,p=H.draw(k,name,DAMP[name])
        (r,t)=response(L,p,f,[0],order,False)[:,:,0]
        t=t*np.exp(-2j*np.pi*f*sum(s for s,_ in L)/C)
        return r,t
    _,g=wall('bnd')
    front,t=wall('out')
    inner,_=wall('in')
    for garden in (True,False):
        G=g if garden else np.ones_like(g)
        face=G**2*front
        primary=G**2*t**2*inner
        secondary=primary*inner*front
        path=1
        for part in (G,t,inner,front,inner,t,G): path=path*part
        assert np.max(abs(path-secondary))<1e-12
        d0,l0=peak(face,f)
        d1,l1=peak(primary,f)
        d2,l2=peak(secondary,f)
        print(name,'calc order',order, 'garden',garden,'dB primary/face, secondary/primary, extra m primary, secondary, departure from twice depth',
              np.round([l1-l0,l2-l1,d1-d0,d2-d0,d2-2*d1+d0],3),flush=True)
if __name__=='__main__':
    print('calculated spreading dB if 27.39 vs 32.39 m plane mirrors',20*np.log10(27.39/32.39))
    for name in sys.argv[2:] or ['G503','G501','G502','G504']: report(name,int(sys.argv[1]))
