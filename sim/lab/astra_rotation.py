"""Compare calculated returns in both orientations using wall recipes only."""
import sys,os
import numpy as np
from astra_tm import stack, C
sys.path.insert(0,'sim')
os.environ.update(VILLA='G501',HARD='1')
import hollow as H
DAMP=dict(G501=3.51,G502=2.02,G503=3.58,G504=4.93)
def response(L,p,f,ang,n,tm):
    # Traverse small blocks to stay below laptop memory limits.
    return np.concatenate([np.stack(stack(L,x,p['period'],ang,n,tm)[:2]) for x in np.array_split(f,1+len(f)//12)],axis=1)
def metrics(out):
    (_,g),(a,b),(r,_)=out
    face=g*g*a
    inner=g*g*b*b*r
    energy=lambda x:10*np.log10(np.mean(abs(x)**2,0))
    def peak(x):
        w=np.blackman(len(x))
        return 20*np.log10(abs(np.fft.fft(x*w[:,None],4096,axis=0)).max(0)/w.sum())
    return np.array([-energy(g*g*b*b),energy(face),energy(inner),energy(inner)-energy(face),peak(inner)-peak(face)])
def run(name,n,step=.025):
    recipes=[H.draw(k,name,DAMP[name]) for k in ['bnd','out','in']]
    ang=[0,10,20,30,40]
    for lo,hi in [(.5,1.5),(1.6,4.8)]:
        f=np.linspace(lo,hi,round((hi-lo)/step)+1)*1e9
        m=[]
        for tm in (False,True):
            out=[response(L,p,f,ang,n,tm) for L,p in recipes]
            if n==6 and not tm:
                ref=H.layers_many(recipes[0][0],f,recipes[0][1]['period'],ang,n)
                assert np.max(abs(out[0]-np.array(ref)))<1e-6
            m.append(metrics(out))
        print(name,lo,n,'calculated dB. angle | losses V H | relative V H | absolute inner gain | relative gain | focused relative gain')
        v,h=m
        for j,a in enumerate(ang):
            print(a,*('%.2f'%x for x in [v[0,j],h[0,j],v[3,j],h[3,j],*(h-v)[2:,j]]),flush=True)
if __name__=='__main__':
    for name in sys.argv[2:] or DAMP:
        run(name,int(sys.argv[1]))
