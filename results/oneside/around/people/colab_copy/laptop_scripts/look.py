import sys; sys.argv=["x","n","G501"]; exec(open("sim/lab/people_v4_echoscore.py").read().split('for tag in ("own"')[0])
import collections
for villa in ("G501","G502"):
    L=load("own"); c=collections.Counter(); a=collections.Counter()
    for r in L:
        kind,who=sort(r); M=[f[:2] for f in r["found"]]
        for x,p in enumerate(r["post"]): c[p,"n"]+=1; c[p,"found"]+=x in who.values(); a[p]+=any(np.hypot(r["people"][x][0]-m[0],r["people"][x][1]-m[1])<=1 for m in M)
    print(villa,{p:f"{c[p,'found']}/{c[p,'n']} called, any mark {a[p]}" for p in ("standing","sitting","lying")})
villa="G501"
for r in load("own"):
    kind,who=sort(r)
    for y in kind:
        m=best(r,y); f=r["found"][y]
        if kind[y]=="person" and m[0]>.5: print("person that would go:",r["floor"],r["draw"],f[:3],"match",m,"of",r["found"][m[2]][:3],"people",r["people"],r["post"],"its echo per place, five strongest",sorted(r["own"][who[y]])[-5:],"mark own",sorted(zip(r["info"][y]["own"],range(32)))[-4:])
        if kind[y]=="false" and np.hypot(f[0]-12.8,f[1]-8.6)<.4:
            q=r["found"][m[2]]; w=who.get(m[2]); print("ghost",r["draw"],round(f[2]),"partner mark",q[:3],"person",(r["people"][w],r["post"][w]) if w is not None else None,"places",[(i,round(v)) for v,i in sorted(zip(r["info"][y]["own"],range(32)))[-3:]],"partner's places",[(i,round(v)) for v,i in sorted(zip(r["info"][m[2]]["own"],range(32)))[-4:]],"all people",r["people"])
