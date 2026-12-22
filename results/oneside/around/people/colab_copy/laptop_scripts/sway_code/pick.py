import csv,sys,random
R=list(csv.DictReader(open(sys.argv[1],encoding="latin1"),delimiter="\t")); s={}
for r in R:
    if r["Vision"]=="Open" and r["Surface"]=="Firm": s.setdefault(r["Subject"],[]).append(r)
random.seed(1); y=[k for k in s if s[k][0]["AgeGroup"]=="Young"]; o=[k for k in s if s[k][0]["AgeGroup"]!="Young"]; print(len(y),"young",len(o),"old",file=sys.stderr)
for k in random.sample(y,24)+random.sample(o,24): print(s[k][0]["Trial"],s[k][0]["AgeGroup"],s[k][0]["Height"])
