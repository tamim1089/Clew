"""Bare wall and Fresnel opening, mirror ground via transmit and receive images.
Units GHz, m. Dip positive. Direct, both single bounces and double ground bounce.
"""
import numpy as np
from astra_door import C,integral
def forecast(R,h,H,width,top=2.1,length=15,x0=0,ref=2,step=.1,window=np.blackman,material=None):
    f=np.linspace(1.6,4.8,161)
    k=2*np.pi*f/C
    win=window(len(f))
    if material is not None:
        win=win*material(f)
    depth=np.arange(-.12,.24,.005)
    phase=np.exp(-2j*np.outer(k,depth))
    def vertical(z,gamma):
        def strip(t):return integral(z-t,k)-integral(-t,k)
        return strip(h)+2*gamma*np.exp(1j*k*h*h/R)*strip(0)+gamma**2*strip(-h)
    W=np.stack([vertical(H,g) for g in [0,-1,1]])
    D=np.stack([vertical(top,g) for g in [0,-1,1]])
    for L in [.45,4.,8.]:
        a=np.arange(-int(L/2/step),int(L/2/step)+1)*step
        t=abs(2*a/L)
        taper=np.where(t<.5,1,.5+.5*np.cos(2*np.pi*(t-.5))) if L>1 else np.ones_like(a)
        z=k[:,None]/R
        phasewalk=np.exp(-1j*z*a**2)*taper
        def patch(x,l,r):
            return ((integral(r-x-a,z)-integral(l-x-a,z))*phasewalk).sum(1)
        def pixel(x):
            wall=patch(x,-length/2,length/2)
            hole=patch(x,x0-width/2,x0+width/2)
            return abs(((W*wall-D*hole)*k*win)@phase)
        door=pixel(x0)
        side=pixel(x0+ref)
        i=side.argmax(1)[:,None]
        same=np.take_along_axis(side/door,i,axis=1)[:,0]
        print('calculated dip dB, L',L,'no ground | mirror - | mirror +')
        print('side peak',np.round(20*np.log10(same),2),'independent peaks',np.round(20*np.log10(side.max(1)/door.max(1)),2))
if __name__=='__main__':
    import sys
    forecast(*map(float,sys.argv[1:]))
