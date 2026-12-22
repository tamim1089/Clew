import sys,json,numpy as np; sys.path[:0]=["sim","sim/lab"]
import lines4_echo as E
r=[]
for v in ("G502","G503","G504","G505"):
    H=E.house(v)
    for a in "xy":
        for t,sp in H["T"][a]:
            # join door gaps under 1.3 m
            s=sorted(sp); m=[list(s[0])]
            for p,q in s[1:]:
                if p-m[-1][1]<1.3: m[-1][1]=q
                else: m.append([p,q])
            r+=[(v,a,q-p) for p,q in m]
    if v=="G502": print(v,{a:[(round(t,2),[(round(p,1),round(q,1)) for p,q in sp]) for t,sp in H["T"][a]] for a in "xy"},H["GAPS"],H["DISTS"],H["NB"],H["DEPTH"])
L=np.sort([q[2] for q in r]); print(len(L),"walls, door gaps closed; lengths",L.round(1).tolist()); 
for k in (1,1.5,2,2.5,3,4): print("metres in walls of at least",k,"m:",round(L[L>=k].sum()/L.sum(),3))
