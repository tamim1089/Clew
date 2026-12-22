import sys,json,collections
R=collections.defaultdict(list)
for l in open(sys.argv[1]): k,j=l.split(" ",1); R[k].append(json.loads(j))
for k in sorted(R):
    r=R[k]; n=sum(x["blobs"] for x in r); print(k,len(r),"villas: blobs",n,"right",sum(x["right"] for x in r),f"({sum(x['right'] for x in r)/max(1,n):.2f}, luck {sum(x['luck']*x['blobs'] for x in r)/max(1,n):.2f})","things found",sum(x["found"] for x in r),"of",sum(x["n_things"] for x in r))
    c=collections.Counter(); t=collections.Counter()
    for x in r:
        for a,b in x["things"].items(): t[a]+=1; c[a]+=b
    print("    "," ".join(f"{a} {c[a]}/{t[a]}" for a in sorted(t)))
