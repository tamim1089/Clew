import sys; sys.argv=["x","n","G501"]; exec(open("sim/lab/people_v4_echoscore.py").read().split('for tag in ("own"')[0])
near=called=infalse=0; one=0; tot={}; N={}
for villa in ("G501","G502"):
    for r in load("own"):
        kind,who=sort(r); M=r["found"]; c=r["cat"]
        for x,p in enumerate(r["post"]):
            N[p]=N.get(p,0)+1; tot[p]=tot.get(p,0)+(x in who.values())
        allm={}; u=set()
        for q,x,y in sorted((np.hypot(p[0]-m[0],p[1]-m[1]),x,y) for x,p in enumerate(r["people"]) for y,m in enumerate(M)):
            if q<=1 and x not in u and y not in allm: u.add(x); allm[y]=x
        if len(u)!=len(who): print("  person only by a mark NOT called a person:",villa,r["floor"],r["draw"],[ (r["people"][x],r["post"][x]) for x in u-set(who.values())])
        ys=[y for y,m in enumerate(M) if np.hypot(m[0]-c[0],m[1]-c[1])<=1]
        if ys: near+=1
        for y in ys:
            d=min(np.hypot(p[0]-M[y][0],p[1]-M[y][1]) for p in r["people"]); print(villa,"floor",r["floor"],"draw",r["draw"],"mark",M[y][:3],"cat",c,"called",kind.get(y,"not a person"),"nearest person",round(float(d),1))
        for y,k in kind.items():
            if villa=="G501" and np.hypot(M[y][0]-12.8,M[y][1]-8.6)<.4: print("   spot 12.8,8.6 draw",r["draw"],"who at 12.94,2.7: person",[r["post"][i] for i,p in enumerate(r["people"]) if p==[12.94,2.7]],"cat",c==[12.94,2.7],"counted as",k)
        if villa=="G501" and c==[12.94,2.7]: print("   cat at 12.94,2.7, draw",r["draw"],"mark near 12.8,8.6:",[ (m[2],kind.get(y,"not a person")) for y,m in enumerate(M) if np.hypot(m[0]-12.8,m[1]-8.6)<.6])
print("floors with a mark at the cat",near,tot,N)
