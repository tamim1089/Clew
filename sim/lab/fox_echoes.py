"""Fox: echo of small and odd reflectors against an endless mirror at the same distance, straight back, 1.6-4.8 GHz. Calculated (Fresnel integral, cylinder and sphere-equivalent formulas)."""
import numpy as np
c=3e8; F=np.linspace(1.6e9,4.8e9,65)
def side(a,R,f,off=0.):  # share of the endless-mirror amplitude from a strip of width a centred 'off' from the mirror point
    lam=c/f; u=np.linspace(off-a/2,off+a/2,4001); k=2*np.pi/lam
    I=np.sum(np.exp(-1j*k*u*u/R))*(u[1]-u[0]); return I/np.sqrt(np.pi*R/(1j*k))
def plate(a,b,R,off=0.): return 10*np.log10(np.mean([abs(side(a,R,f,off)*side(b,R,f))**2 for f in F]))
def cyl(r,L,R): return 10*np.log10(np.mean([abs(np.sqrt(r/(R+r))*side(L,R,f))**2 for f in F]))
def rcs(s,R): return 10*np.log10(s/(np.pi*R*R))
if __name__=="__main__":
    for R in (2.,4.,6.):
        print(f"R={R} m: wall 1 x 3 m {plate(1,3,R):.1f} | 0.5 x 3 {plate(.5,3,R):.1f} | 0.25 x 3 {plate(.25,3,R):.1f} | door frame steel 5 cm x 2.1 m {plate(.05,2.1,R):.1f} | lintel 1.2 x 0.1 {plate(1.2,.1,R):.1f}"
              f" | pipe 2 cm dia 2.5 m {cyl(.01,2.5,R):.1f} | rebar 16 mm {cyl(.008,3,R):.1f} | wall end 10 cm x 3 {plate(.1,3,R):.1f} | counter 2.7 x 0.9 {plate(2.7,.9,R):.1f} | wardrobe 1.5 x 2.2 {plate(1.5,2.2,R):.1f} | fridge side .8x1.8 {plate(.8,1.8,R):.1f}"
              f" | person 1 m2 {rcs(1,R):.1f} | person .1 m2 {rcs(.1,R):.1f}")
    print("wall wider than it is 1 m short, against long wall at 4 m: %.1f dB"%(plate(.8,3,4)-plate(6,3,4)))
    lam=c/np.array([1.6e9,3.2e9,4.8e9])
    print("Rayleigh roughness limit lambda/8 mm",np.round(lam/8*1000,1),"; diffuse share of power for 1,2 mm rms",[np.round(1-np.exp(-(4*np.pi*s/lam)**2),3) for s in (.001,.002)])
    for p in (.4,.2): print("block pitch %.1f m: extra backscatter angles (deg)"%p,[list(np.round(np.degrees(np.arcsin([m*l/(2*p) for m in (1,2,3) if m*l/(2*p)<1])),1)) for l in lam])
    for d,er in ((.2,2.5),(.2,5.24),(.1,3.91)): print("slab %.0f cm er %.2f: front-back optical %.0f cm, ripple spacing %.0f MHz"%(d*100,er,100*d*np.sqrt(er),c/(2*d*np.sqrt(er))/1e6))
