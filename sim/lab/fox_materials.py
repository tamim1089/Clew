"""Fox: one-way loss and echo of building materials, 1.6-4.8 GHz. Calculated (ITU-R P.2040-4 Table 3, slab formula) plus Stone NISTIR 6055 fits (measured by others, 3-8 GHz)."""
import numpy as np
F=np.linspace(1.6e9,4.8e9,321); c=299792458.0; Z0=376.73
M=dict(concrete=(5.24,0,.0462,.7822),brick=(3.91,0,.0238,.16),plasterboard=(2.73,0,.0085,.9395),wood=(1.99,0,.0047,1.0718),glass=(6.31,0,.0036,1.3394),chipboard=(2.58,0,.0217,.78),marble=(7.074,0,.0055,.9262),ceiling=(1.48,0,.0011,1.075))
def eps(m,f,extra_s=0.,extra_e=0.):
    a,b,cc,d=M[m] if isinstance(m,str) else (1,0,0,0); fg=f/1e9
    return a*fg**b+extra_e-1j*(cc*fg**d+extra_s)/(2*np.pi*f*8.854e-12)
def slab(layers,f=F,th=0.,pol='TE'):
    """layers: (eps array or None for sheet, thickness m or sheet impedance). Returns complex R,T."""
    k0=2*np.pi*f/c; s=np.sin(th); A=np.ones_like(f,complex);B=0*A;C=0*A;D=A.copy()
    Ya=np.cos(th)/Z0 if pol=='TE' else 1/(Z0*np.cos(th))
    for e,d in layers:
        if e is None: a,b,cc,dd=1,0,1/d,1   # shunt sheet of impedance d
        else:
            q=np.sqrt(e-s*s); Y=q/Z0 if pol=='TE' else e/(q*Z0); ph=k0*q*d
            a,b,cc,dd=np.cos(ph),1j*np.sin(ph)/Y,1j*Y*np.sin(ph),np.cos(ph)
        A,B,C,D=A*a+B*cc,A*b+B*dd,C*a+D*cc,C*b+D*dd
    den=(A+B*Ya)*Ya+(C+D*Ya)
    R=((A+B*Ya)*Ya-(C+D*Ya))/den; T=2*Ya/den
    return R,T
db=lambda x:10*np.log10(np.mean(np.abs(x)**2)+1e-30)
def mesh(s,r,f=F):  # square wire mesh as shunt inductance
    w=2*np.pi*f; return 1j*w*4e-7*np.pi*s/(2*np.pi)*np.log(1/(1-np.exp(-2*np.pi*r/s)))
def row(name,layers,th=0.):
    r=[slab(layers,th=th,pol=p) for p in ('TE','TM')]
    R=np.r_[r[0][0],r[1][0]];T=np.r_[r[0][1],r[1][1]]
    lo=slab(layers,F[:80],th) if False else None
    a=10*np.log10(np.mean(np.abs(r[0][1][:80])**2)+1e-30);b=10*np.log10(np.mean(np.abs(r[0][1][-80:])**2)+1e-30)
    print(f"{name:44s} loss once {-db(T):6.1f} dB (1.6-2.4: {-a:5.1f}, 4.0-4.8: {-b:5.1f})  echo {db(R):6.1f} dB")
    return -db(T),db(R)
e=lambda m,**k:eps(m,F,**k)
if __name__=="__main__":
    con=e('concrete'); gl=e('glass'); pb=e('plasterboard'); air=np.ones_like(F)+0j
    row("concrete 20 cm dry (column, shear wall)",[(con,.2)])
    row("concrete 30 cm",[(con,.3)])
    row("floor slab 25 cm concrete",[(con,.25)])
    row("roof slab 25 cm + 8 mm bitumen(er 2.6)",[(np.full_like(F,2.6-.03j,complex),.008),(con,.25)])
    row("stone cladding 3 cm marble alone",[(e('marble'),.03)])
    row("inner block as 10 cm brick",[(e('brick'),.1)])
    for s in (.02,.05,.1): row(f"concrete 20 cm + extra damp sigma {s} S/m, er+1",[(eps('concrete',F,s,1.0),.2)])
    row("aluminium foil 9 um on foam (sheet)",[(None,1/(3.5e7*9e-6)),(air*1.05,.05)])
    for rs in (2,8,20): row(f"low-e glass, sheet {rs} ohm/sq + 6 mm glass",[(gl,.006),(None,rs)])
    row("plain glass 6 mm",[(gl,.006)]); row("glass partition 10 mm",[(gl,.01)]); row("double glazing 6-12-6 no coating",[(gl,.006),(air,.012),(gl,.006)])
    row("steel door 1 mm skin (sheet)",[(None,1/(6e6*1e-3))])
    for s,r in ((.012,.0005),(.025,.0005),(.05,.0008),(.1,.003),(.14,.0095),(.07,.0095),(.2,.006)):
        row(f"wire grid {s*1000:.0f} mm, wire {2*r*1000:.0f} mm",[(None,mesh(s,r))])
    row("gypsum partition 2x12.5 mm + 7 cm gap",[(pb,.0125),(air,.07),(pb,.0125)])
    row("false ceiling 12.5 mm gypsum",[(pb,.0125)]); row("ceiling tile 15 mm",[(e('ceiling'),.015)])
    for th in (30,45,60): row(f"concrete 10 cm equiv at {th} deg",[(con,.1)],np.radians(th))
    row("concrete 10 cm at 0 deg",[(con,.1)])
    row("plaster 2 cm on concrete 20",[(pb,.02),(con,.2)]); row("tile 8 mm(er 6) + mortar 2 cm on concrete 10",[(np.full_like(F,6-.1j,complex),.008),(e('brick'),.02),(con,.1)]); row("same wall no tile",[(e('brick'),.02),(con,.1)])
    print("-- NIST 6055 polynomial fits, 3-8 GHz, decimal transmission (measured by others)")
    fit=dict(masonry203=[-3.5380e-2,2.2871e-1,-1.1111e-1,3.0930e-2,-4.8634e-3,3.8809e-4,-1.2190e-5],
      plainC203=[8.5008e-3,-5.7899e-3,2.7328e-3,-7.0006e-4,9.3971e-5,-6.4726e-6,1.8601e-7],
      RC1pct=[.0072087,-.0039265,.0017313,-4.1259e-4,4.91e-5,-2.89e-6,7.07e-8],
      RC2pct=[2.8272e-3,3.0774e-4,-3.6695e-4,1.3022e-4,-2.7350e-5,2.7480e-6,-9.9968e-8],
      rebar140=[-.79473,1.4472,-.66937,.18363,-.027857,2.1365e-3,-6.4617e-5],
      rebar70=[-.27782,.79174,-.39285,.11412,-.017376,1.2969e-3,-3.76e-5])
    for n,m in fit.items():
        v=[np.polyval(m[::-1],x) for x in (3.2,4.0,4.8)]
        print(f"{n:10s} 3.2/4.0/4.8 GHz: "+" ".join(f"{x:.4f} ={-20*np.log10(abs(x)):5.1f} dB" for x in v))
