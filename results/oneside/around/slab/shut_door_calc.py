# Calculated: 0.95 m shut wooden door in a 10 cm block wall, seen through a 20 cm outer wall. Does the echo's depth shape tell door from wall?
import numpy as np
c=299792458.; f=np.linspace(1.6e9,4.8e9,81); k=2*np.pi*f/c; rng=np.random.default_rng(0)
def slab(eps,sig,t):
    n=np.sqrt(eps-1j*sig/(2*np.pi*f*8.854e-12)); g=(1-n)/(1+n); p=np.exp(-1j*k*n*t); d=1-g**2*p**2
    return g*(1-p**2)/d,(1-g**2)*p/d
Rw,_=slab(3.5,.03,.1); Rd,_=slab(1.99,.012,.04); _,To=slab(3.5,.03,.2); To=To*np.exp(1j*k*np.sqrt(3.5)*.2)   # the imager takes the outer wall delay out
xs=np.arange(-3,4,.03); zs=np.arange(-1.0,1.6,.06); ant=np.arange(-2.5,3.5,.1)
def scan(D,door):
    X,Z=np.meshgrid(xs,zs,indexing="ij"); isd=(X>0)&(X<.95)&door; H=np.zeros((len(ant),len(f)),complex)
    for i,a in enumerate(ant):
        r=np.sqrt((X-a)**2+D**2+Z**2); w=(D/r)/r**2
        for j in range(len(f)):
            e=np.exp(-2j*k[j]*r)*w; H[i,j]=k[j]*To[j]**2*(Rw[j]*e[~isd].sum()+Rd[j]*e[isd].sum())
    return H
px=np.arange(-1.5,2.5,.1); dz=np.arange(-.1,.45,.02); win=np.hanning(len(f))
def image(H,D):
    I=np.zeros((len(px),len(dz)),complex)
    for m,x in enumerate(px):
        for n,q in enumerate(dz):
            r=np.sqrt((ant-x)**2+(D+q)**2); g=np.abs(ant-x)<.6; I[m,n]=(H[g]*win*np.exp(2j*k*r[g,None])).sum()
    return np.abs(I)
for D in (4.,7.):
    I0=image(scan(D,False),D)[20]; q=[n for n in range(1,len(dz)-1) if I0[n]>I0[n-1] and I0[n]>=I0[n+1]]; print('plain wall, peaks (m, dB):',[(round(float(dz[n]),2),round(float(20*np.log10(I0[n]/I0.max())),1)) for n in q])
    H=scan(D,True); s=np.abs(H).std()
    for snr in (99,20,10):
        out=[]
        for t in range(1 if snr==99 else 12):
            N=(rng.standard_normal(H.shape)+1j*rng.standard_normal(H.shape))*np.sqrt((abs(H)**2).mean()/2)*10**(-snr/20)
            I=image(H+N,D); fr=I[:,(dz>-.06)&(dz<.06)].max(1); bk=I[:,(dz>.14)&(dz<.26)].max(1); out.append(20*np.log10(np.c_[fr,bk/fr]))
        o=np.array(out); ind=(px>.2)&(px<.75); far=(px<-.4)|(px>1.35)
        a,b=o[:,ind,1].mean(1),o[:,far,1].mean(1)
        print(f"wall {D:.0f} m away, SNR {snr}: strength door {o[:,ind,0].mean()-o[:,far,0].mean():+.1f} dB against wall | second echo against first: door {a.mean():.1f}, wall {b.mean():.1f} dB, spread inside wall {o[:,far,1].std():.1f}")
