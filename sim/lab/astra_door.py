"""Calculated scalar, uniform illumination. No sidewalls, ground, glass or noise."""
import numpy as np
from scipy.special import fresnel, roots_legendre
C=.299792458  # metres * GHz
H=np.array([1.2,1.5,1.6,2.3,2.8,3.3,3.9,4,4.1,4.2,4.3,4.55,4.8,5.4,5.9,6.2])
W=[None,.45,8,12]
def integral(z,k):
    s,c=fresnel(z*np.sqrt(2*k/np.pi))
    return (c+1j*s)*np.sqrt(np.pi/(2*k))
def numeric(z,k,n=128):
    x,w=roots_legendre(n)
    return (np.exp(1j*k[...,None]*(z[...,None]*(x+1)/2)**2)@w)*z/2
def fields(h,f,R,L,width=1,top=3.5,I=integral):
    # Quadratic two-way phase. Remove the phase to the doorway centre at each stop.
    k=2*np.pi*f/(C*R)
    h=np.atleast_1d(h)[:,None]
    wall=I(top-h,k)-I(-h,k)
    hole=I(2.1-h,k)-I(-h,k)
    if L is None:
        return wall-hole,wall
    # Integrate over stop coordinate analytically. Remaining kernel at wall offset x
    # is exp(ik*x^2) sinc(k*L*x/pi). Infinite plane before refocus = sqrt(i*pi/k).
    x,w=roots_legendre(128)
    x=(x+1)*width/4
    part=(np.exp(1j*k[:,None]*x*x)*np.sinc(k[:,None]*x*L/np.pi))@w*width/2
    full=np.sqrt(1j*np.pi/k)*I(np.array(L/2),k).conj()*2/L
    return wall*full-hole*part,wall*full
def db(a,b):
    return 20*np.log10(abs(b.mean(-1)/a.mean(-1)))
def table(f,R,I=integral):
    return np.stack([db(*fields(H-np.where(H>=3.5,3.5,0),f,R,L,I=I)) for L in W],axis=1)
if __name__=='__main__':
    for band in [(.5,1.5),(1.6,4.8)]:
        f=np.linspace(*band,401)
        A=np.stack([table(f,R) for R in range(24,39)])
        error=abs(A[-1]-table(f,38,numeric)).max()
        print('Calculated',band,'GHz. Quadrature error',error,'dB')
        assert error<.01
        print('Height | ideal | 0.45 m | 8 m | 12 m | useful walk lengths')
        for h,a in zip(H,A.transpose(1,2,0)):
            print('%4.2f'%h,' '.join('%5.1f..%5.1f'%(v.min(),v.max()) for v in a),
                  [W[i] for i in [2,3] if min(a[i])>=6 and min(a[i]-a[1])>=3])
