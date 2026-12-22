"""Second, simpler calculation of the reflection of solid and hollow block in the four band parts: layers, straight on, webs smeared into an even middle layer. Checks sim/lab/block_shape.py."""
# Independent check: plane wave on layers, straight on. Hollow block = plaster, shell, cavity (mix of air and webs), shell, plaster.
import numpy as np
def refl(layers,f):
    k0=2*np.pi*f/299792458.; M=np.tile(np.eye(2,dtype=complex),(len(f),1,1))
    for e,t in layers:
        n=np.sqrt(e+0j); d=k0*n*t; L=np.array([[np.cos(d),1j*np.sin(d)/n],[1j*n*np.sin(d),np.cos(d)]]).transpose(2,0,1); M=M@L
    A,B,C,D=M[:,0,0],M[:,0,1],M[:,1,0],M[:,1,1]; q=A+B+C+D; return (A+B-C-D)/q, 2/q
f=np.linspace(1.6e9,4.8e9,401); E=np.array([1.6,2.4,3.2,4.,4.8])*1e9
def bands(x): return [round(float(10*np.log10(np.mean(np.abs(x[(f>=a)&(f<=b)])**2))),1) for a,b in zip(E[:-1],E[1:])]
c=6*(1-.05j); p=4*(1-.04j); w=.25
for n,L in {"solid 20 cm":[(c,.2)],"hollow, plaster 15 mm":[(p,.015),(c,.035),(1+(c-1)*w,.13),(c,.035),(p,.015)],"hollow, bare":[(c,.035),(1+(c-1)*w,.13),(c,.035)],"hollow 15 cm, bare":[(c,.03),(1+(c-1)*w,.09),(c,.03)]}.items():
    r,t=refl(L,f); print(f"{n:24s} reflected {bands(r)} spread {max(bands(r))-min(bands(r)):.1f}  through {bands(t)}")
