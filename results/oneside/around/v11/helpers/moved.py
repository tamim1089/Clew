import sys; sys.path[:0]=["sim","sim/lab"]
from bare_house_score import *
Q=[]
for s in SD:
    q=[]
    for r in ROWS:
        x,G,M=level2(f"{P}REAL_hollow_{v}_{s}.npz",s,r,None); S=level2(f"{P}SHELL_fair_hollow_{v}_{s}.npz",s,r,None)[2]; S=np.maximum(maximum_filter1d(np.nan_to_num(S,nan=-999.),2*int(.10/DG)+1,axis=1),FLOOR); q.append(peaks(M)&(np.nan_to_num(M-S,nan=-999.)>=10))
    Q.append((s,x,G,q[0]|q[1],*truth(s,x)))
for sh in (0,-2.5,-1.5,-1,1,1.5,2.5,4):
    J={};n=inn=h=0
    for s,x,G,pk,has,at in Q:
        for w in range(len(has)):
            for i in np.flatnonzero(has[w]):
                p=at[w,i]+sh; n+=1
                if not G[0]<=p<=G[-1]: continue
                inn+=1; t=bool((np.abs(G[pk[i]]-p)<=.2).any()); h+=t; k=(s in("back","front"),w,round(float(x[i]),1)); J[k]=J.get(k,False) or t
    print(f"moved {sh:+.1f} m: {inn/n:.2f} of the metres in range, heard there {h/inn:.2f} each side counted, joined {np.mean(list(J.values())):.2f}")
