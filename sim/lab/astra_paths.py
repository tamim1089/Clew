"""Delay budget, plane wave. Absolute phase before path removal in metres of depth."""
from astra_double import H,response,DAMP,C
from scipy.signal.windows import blackmanharris
import numpy as np
import sys
def calc(name,n=6):
    f=np.linspace(.5,1.5,201)*1e9
    a=np.array([0,2,5,10,20])
    def sheet(key):
        L,p=H.draw(key,name,DAMP[name])
        r,t=response(L,p,f,a,n,False)
        return r,t*np.exp(-2j*np.pi*f[:,None]*sum(d for d,_ in L)/C*np.cos(np.radians(a)))
    _,g=sheet('bnd')
    r,b=sheet('out')
    i,s=sheet('in')
    d=np.arange(-.5,2,.001)
    mat=np.exp(-4j*np.pi/C*np.outer(d,f))
    def pulse(x,w=np.blackman,limit=2):
        sel=abs(d)<limit
        A=abs(mat[sel]@(w(len(f))[:,None]*x))
        return d[sel][A.argmax(0)]
    face=pulse(g*g*r)
    clip=pulse(g*g*r,limit=.45)
    inner=g*g*b*b*i
    old=pulse(inner)
    peak=pulse(inner,blackmanharris)
    extra=pulse(inner*s*s,blackmanharris)
    print(name,'calculated m, angle face clipped innerBlackman innerBH residual(.36) via extra wall')
    for cols in zip(a,face,clip,old,peak,peak-clip[0]-.36,extra-clip[0]-.36):
        print(*np.round(cols,3),flush=True)
if __name__=='__main__':
    for v in sys.argv[1:] or ['G503','G501','G502','G504']:calc(v)
