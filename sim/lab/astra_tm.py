"""1D periodic stack, exp(-iwt). Returns tangential E reflection, forward E transmission.
Assumes air both sides. Slots parallel to magnetic field (TM), no vertical tilt.
Use same convention as hollow.layers_many at normal incidence, before conjugation.
"""
import numpy as np
C=299792458.
def root(z):
    q=np.sqrt(z+0j)
    return np.where(q.imag<0,-q,q)

def modes(cells,f,k,N,tm):
    m=np.arange(-N,N+1)
    eye=np.eye(len(m))
    if len(cells)==1:
        e=np.broadcast_to(cells[0][1](f),f.shape)[:,None,None]
        q=root(e-k*k)
        return eye+0j,eye*(q/e if tm else q)[...,None,:],q
    d=np.subtract.outer(m,m)
    e=np.zeros((len(f),1,len(m),len(m)),complex)
    recip=np.zeros_like(e)
    x=0
    for width,eps in cells:
        g=width*np.sinc(width*d)*np.exp(-2j*np.pi*d*(x+width/2))
        v=np.broadcast_to(eps(f),f.shape)[:,None,None,None]
        e+=v*g
        recip+=g/v
        x+=width
    if tm:
        # H along slot. Normal D and tangential E continuous across each web.
        # Apply inverse rule to the discontinuous product forming tangential E.
        op=np.linalg.solve(recip,eye-k[..., :,None]*np.linalg.inv(e)*k[...,None,:])
    else:
        op=e-eye*k[...,None,:]**2
    q2,W=np.linalg.eig(op)
    q=root(q2)
    return W,(recip@W if tm else W)*q[...,None,:],q

def stack(L,f,period,angles,N,tm=True):
    f=np.asarray(f,float)
    k=np.sin(np.deg2rad(angles))[None,:,None]+np.arange(-N,N+1)*C/(f[:,None,None]*period)
    y=root(1-k*k)
    I=np.eye(2*N+1)
    air=I*y[...,None,:]
    # Reflection and transmission of everything to the right in that medium's basis.
    wr,vr=I,air
    r,t=0*air,I
    n=len(I)
    for depth,cells in list(L)[::-1]+[(0,None)]:
        if cells is None:
            w,v=I,air
        else:
            w,v,q=modes(cells,f,k,N,tm)
        # Incoming amplitude a on the left, forward amplitude b on the right
        # 2a = [w^-1 wr (1+r) + v^-1 vr (1-r)] b.
        a=np.linalg.solve(w,wr@(I+r))
        b=np.linalg.solve(v,vr@(I-r))
        u=2*np.linalg.inv(a+b)
        t=t@u
        r=a@u-I
        wr,vr=w,v
        if depth:
            p=np.exp(2j*np.pi*f[:,None,None]*depth*q/C)
            r=p[..., :,None]*r*p[...,None,:]
            t=t*p[...,None,:]
    flux=(np.maximum(y.real,0)/y.real[...,N,None]*(abs(r[...,N])**2+abs(t[...,N])**2)).sum(-1)
    return (-1 if tm else 1)*r[...,N,N],t[...,N,N],flux

def layers_many(L,f,period,angles,N):
    return stack(L,f,period,angles,N)[:2]

if __name__=='__main__':
    f=np.array([.5,.9,1.,1.6,3.2,4.8])*1e9
    angles=[0.,10.,20.,30.,40.]
    e=6+.3j
    v=np.cos(np.deg2rad(angles))
    q=root(e-1+v*v)
    r=(q-e*v)/(q+e*v)
    p=np.exp(2j*np.pi*f[:,None]*.20*q/C)
    R,T=layers_many([(.2,[(1,lambda f:e)])],f,.2,angles,6)
    err=max(abs(R-r*(1-p*p)/(1-r*r*p*p)).max(),abs(T-p*(1-r*r)/(1-r*r*p*p)).max())
    print('calculated slab error',err)
    if err>1e-6: print(R[0],(r*(1-p*p)/(1-r*r*p*p))[0],T[0],(p*(1-r*r)/(1-r*r*p*p))[0])
    assert err<1e-6
    def recipe(e):
        skin=(.05,[(1,lambda f:e)])
        return [skin,(.1,[(.25,lambda f:e),(.75,lambda f:1)]),skin]
    energy=stack(recipe(6),f,.2,angles,6)[2]
    print('calculated lossless error',np.max(abs(energy-1)))
    assert np.max(abs(energy-1))<1e-6
    for n in [6,8,12,20,32]:
        print('calculated bare, 1 & 3.2 GHz order',n,-80*np.log10(abs(layers_many(recipe(e),f[[2,4]],.2,[0],n)[1][:,0])))
