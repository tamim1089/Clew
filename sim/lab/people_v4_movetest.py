import os; os.environ["MOVE"]="measured"
import people_v4_run as R4, numpy as np, torch
Q=R4.Q; F=R4.F; r=np.random.default_rng(1); H=R4.SimM.__new__(R4.SimM); f=Q.Field.__new__(Q.Field); H.f=f
f.np,f.fl=1,0; f.body=np.array([[5,5,1.2],[5,5,.2]],float); f.ant=[np.c_[np.arange(16)*.2,np.zeros(16)-7,np.repeat([2.,.6],8)]]; m=160
I=np.array([(0,j,b) for b in (0,1) for j in range(16) for _ in range(10)]); f.I=I; f.key=(I[:,0]*2+I[:,2])*16+I[:,1]; N=len(I); f.n=r.integers(0,3,N); f.verts=r.uniform(-3,9,(N,8,3)); f.a=(r.standard_normal(N)+1j*r.standard_normal(N))*1e-3; f.tau=r.uniform(4e-8,9e-8,N)+0j; f.fac=np.ones((N,2),complex); f.tones=F[[0,-1]]; f.f0=np.zeros(len(F),int); f.fw=np.linspace(0,1,len(F)).astype(np.float32)
n=480; K=96; B=np.array([np.cos(np.pi*k*(np.arange(n)+.5)/n) for k in range(1,K+1)]); H.B=B/np.linalg.norm(B,axis=1)[:,None]; H.pl=[0]; H.P=f.body[:1,:2]; H.amp0=1.; H.pi=torch.tensor(np.arange(32)%8); H.pj=torch.tensor(8+np.arange(32)%8)
for post in R4.POST:
    for sc in (1.,.05):
        b=dict(cat=False,face=2.,hz=.25,db=0.,lat=[.01,.02,-.03],post=post,chest=3.1*sc,belly=9*sc,rms=(8.*sc,5.*sc) if post=="standing" else (.7*sc,.6*sc) if post=="sitting" else (0,0)); y=H.echo(0,b,0,[],np.random.default_rng(5))
        # direct sum over all paths at every moment, no power series
        rng=np.random.default_rng(5); t=np.arange(n)/R4.RATE; wv=np.sin(2*np.pi*.25*t*(1+.03*rng.standard_normal())+rng.uniform(0,6.28))/2e3; fc=np.array([np.cos(2.),np.sin(2.)]); sd=np.array([-fc[1],fc[0]]); sw=(H.slow(rng)[:,None]*b["rms"][0]*fc+H.slow(rng)[:,None]*b["rms"][1]*sd)*1e-3
        c=f.ant[0][:,:2].mean(0)-H.P[0]; c/=np.linalg.norm(c); e=np.array([-c[1],c[0]]); up=np.array([0,0,1.]) if post=="lying" else np.r_[fc,0]
        if post=="lying": pts=[(np.r_[fc*.15,.35],.3,0,b["chest"]),(np.r_[-fc*.15,.35],.3,0,b["belly"])]
        else:
            q,z=((1.2,.7,1.6),(0,-.5,.4)) if post=="standing" else ((.95,.1,1.3),(-.4,-.75,0)); pts=[(np.r_[c*[.13,.08,.08][j]+e*b["lat"][j],z[j]],[.6,.3,.1][j],q[j]/.95,b["chest"]*(j==0)) for j in range(3)]
        sl=f.rows(0,1 if post=="lying" else 0); k=I[sl][:,1]; nn=f.n[sl]; L=np.where((nn>0)[:,None],f.verts[sl][np.arange(len(k)),np.maximum(nn-1,0)],f.ant[0][k]); u=L-f.body[1 if post=="lying" else 0]; u/=np.linalg.norm(u,axis=1)[:,None]; tn=np.array([0,200,400]); E=0
        for off,w,g,mm in pts:
            d=u[:,:2]@(sw*g).T+(.2+.8*np.maximum(u@up,0))[:,None]*wv*mm+(u@off)[:,None]; W=f.a[sl][:,None]*np.exp(-2j*np.pi*f.tau[sl].real[:,None]*(F[tn]-Q.FC)); G=np.zeros((n,16,3),complex)
            for x in range(len(k)): G[:,k[x]]+=W[x]*np.exp(2j*np.pi*F[tn]/R4.C0*d[x][:,None])
            E=E+G[:,H.pi.numpy()]*G[:,H.pj.numpy()]*w**.5
        D=np.einsum("kt,tpf->kpf",H.B,E-E.mean(0))*2/np.sqrt(n); print(post,sc,"difference to the direct sum, dB below the echo:",(10*np.log10((abs(y[:,:,tn].numpy()-D)**2).sum((0,1))/(abs(D)**2).sum((0,1)))).round(1))
