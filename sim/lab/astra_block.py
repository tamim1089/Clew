"""Independent modal matching in Fourier space. exp(-iwt), SI lengths and GHz."""
import numpy as np
C=.299792458
def block(f,order=8,eps=6+.3j,p=.20,void=.75,d=.20,face=.05,pl=0,pe=6+.3j,pol='E'):
    j=np.arange(-order,order+1)
    n=len(j)
    eye=np.eye(n,dtype=complex)
    K=np.diag(j*C/(p*f))
    # Air slot centred in each period
    a=void*np.sinc(void*np.subtract.outer(j,j))
    def layer(e,w,slot=False):
        M=e*eye
        if slot:
            E=M+(1-e)*a
            if pol=='E':
                val,U=np.linalg.eig(E-K@K)
                Y=U
            else:
                inv=eye/e+(1-1/e)*a
                val,U=np.linalg.eig(np.linalg.solve(inv,eye-K@np.linalg.solve(E,K)))
                Y=inv@U
        else:
            val=e-np.diag(K)**2+0j
            U=eye
            Y=U if pol=='E' else U/e
        q=np.sqrt(val)
        q=np.where(q.imag<0,-q,q)
        return U,Y*q,np.exp(2j*np.pi*f*w/C*q)
    air=layer(1,0)
    skin=[layer(pe,pl)] if pl else []
    skin+=[layer(eps,face)]
    layers=skin+[layer(eps,d-2*face,True)]+skin[::-1]
    # Unknowns are forward waves at left and backward waves at right of each layer.
    # Match the two tangential fields, retaining only decaying exponentials.
    N=2*n*(len(layers)+1)
    A=np.zeros((N,N),complex)
    b=np.zeros(N,complex)
    for i,((U,Y,P),(V,Z,Q)) in enumerate(zip([air]+layers,layers+[air])):
        k=2*i*n
        M=np.block([[U*P,U,-V,-V*Q],[Y*P,-Y,-Z,Z*Q]])
        A[k:k+2*n,max(0,k-n):k+3*n]=M[:,n if i==0 else 0:3*n if i==len(layers) else 4*n]
        if not i: b[:2*n]=-M[:,order]
    x=np.linalg.solve(A,b)
    flux=air[1].diagonal().real
    return x[-n+order], x[order], flux@(abs(x[:n])**2+abs(x[-n:])**2)
if __name__=='__main__':
    for pol in ['E','H']:
        for f in (.9,3.2):
            _,_,energy=block(f,eps=6+0j,pol=pol)
            print('Calculated lossless energy',pol,f,energy)
            assert abs(energy-1)<1e-6
        for lo,hi in [(.5,1.5),(1.6,4.8)]:
            f=np.linspace(lo,hi,101)
            t=np.array([block(u,pol=pol)[0] for u in f])
            loss=-80*np.log10(abs(t))
            print('Calculated two walls round trip dB',pol,lo,hi,
                  'centre / median / energy',np.round([loss[50],np.median(loss),-10*np.log10(np.mean(abs(t)**8))],2))
