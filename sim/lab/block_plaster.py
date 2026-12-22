import sys; sys.path[:0]=["sim","sim/lab"]; import numpy as np, block_shape as B
g=(1.6,2.,3.2,4.,4.8)
def go(name,e,tan,pl,pt):
    c=B.eps(e,tan); p=B.eps(4.5,pt); q=[(pl,[(1.,p)])] if pl else []; L=q+[(.034,[(1.,c)]),(.126,[(.0695/.1975,c),(.128/.1975,B.air)]),(.034,[(1.,c)])]+q; o=[]; all_=[]
    for lo,hi in ((.5e9,2e9),(3e9,8e9)):
        f=np.arange(lo,hi+1,.05e9); t=np.array([B.layers([(a,[(w,k(x)) for w,k in b]) for a,b in L],x,.1975,N=7)[1] for x in f]).conj(); T=np.arange(-1.5e-9,3e-9,.02e-9); E=np.exp(2j*np.pi*np.outer(T,f)); T0=T[abs(E@(t*np.hanning(len(f)+2)[1:-1])).argmax()]; x=(T-T0)/.5e-9; w=np.where(abs(x)<1,np.i0(6*np.sqrt(np.clip(1-x**2,0,1)))/np.i0(6),0); G=np.exp(-2j*np.pi*np.outer(f,T))@((E@t)*.05e9*.02e-9*w); o+=[round(float(np.interp(k*1e9,f,20*np.log10(abs(G)))),1) for k in g if lo<=k*1e9<=hi]
    f=np.arange(1.6e9,4.81e9,.05e9); u=20*np.log10(abs(np.array([B.layers([(a,[(w,k(x)) for w,k in b]) for a,b in L],x,.1975,N=7)[1] for x in f]))); print(f"{name:44s} gated {o} mean {np.mean(o):.1f} | all arrivals mean {u.mean():.1f}, from {u.max():.1f} to {u.min():.1f}",flush=True)
print("Stone measured: -10.9 -11.3 -14.9 .. -14.8")
go("bare",6.,.05,0,0)
for pl in (.015,.020): 
    for pt in (.03,.08): go(f"plaster {pl*1e3:.0f} mm, loss {pt}",6.,.05,pl,pt)
for d in (.08,.12): go(f"plaster 15 mm, all loss tangents {d}",6.,d,.015,d)
