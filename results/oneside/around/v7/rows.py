"""Do the false lines of the low and the high antenna row meet? G501, three sides, simulated. Exploratory, not a frozen test."""
import numpy as np, lines4_two as R, lines4_stand as S, lines as Lz
P_,A,V=Lz.P,Lz.A,Lz.H.V; W,D=float(A.W),float(A.DEPTH); T={a:[[float(t),[[float(p),float(q)] for p,q in s]] for _,t,s in P_.truth(a)] for a in "xy"}; tot=[]
print("DISTS",V.DISTS)
for s in ("west","east","back"):
    d=np.fromfile(f"data/err/soft0/spray_G501_h_{s}_cf0.3_rep.bin",np.float32).reshape(-1,5); w,dep=(W,D) if s=="back" else (D,W); d=d[(d[:,0]>0)&(d[:,0]<w)&(d[:,1]>.2)&(d[:,1]<dep)]; nx,ny=int(np.ceil(w/.1)),int(np.ceil(dep/.05)); L,H=(R.row(d,q,nx,ny) for q in (R.LOW,R.HIGH)); nb={k:float(n["d"]) for k,n in V.OUT["neighbours"].items()}
    O,o,cols=S.truth(s,T,W,D,L.shape[0],ny); y=(np.arange(ny)+.5)*.05; e=(O==0)&(y<9)[None]; cl,ch=R.copies(V.GAPS[s],V.DISTS[s],nb.get(s)); hs=np.unique(np.round(d[:,2],2)); lo,hi=(L>=.5),(H>=.5)
    print(f"{s}: heights {hs}\n   empty places marked on half or more: low {lo[e].mean():.2f}, high {hi[e].mean():.2f}, both {(lo&hi)[e].mean():.2f}, both if they had nothing to do with each other {np.mean([lo[:,j][e[:,j]].mean()*hi[:,j][e[:,j]].mean() for j in range(14,ny) if e[:,j].any()]):.2f}")
    for n in (1,2,3):
        t=(O==1)&(o==n)&(y<14)[None]
        if t.any(): print(f"   true places, {('nothing','one wall','two or more')[n-1]} in front: low {lo[t].mean():.2f}, high {hi[t].mean():.2f}, both {(lo&hi)[t].mean():.2f} ({t.sum()})")
    for n,M,c in (("low",L,cl),("high",H,ch)):
        p=np.nanmean(np.where(e,M,np.nan),0); k=[j for j in range(14,ny) if e[:,j].mean()>.3 and p[j]>=.5 and p[j]==np.nanmax(p[max(j-5,0):j+6])]; print(f"   false lines {n}: {[(round(float(y[j]),2),round(float(p[j]),2)) for j in k]} | copies expected {[round(q,2) for q in c if q>.3]}")
