import json,re,glob,subprocess,time
D=json.load(open("/home/hex/ai-bridge/problems_done.json")); A=json.load(open("/home/hex/ai-bridge/problems_answers.json"))
now=int(time.time())
def blame(p):
    o=subprocess.run(["git","blame","--line-porcelain","--",p],capture_output=True,text=True).stdout; t=None; r=[]
    for l in o.split("\n"):
        if l.startswith("committer-time "): t=int(l.split()[1])
        elif l.startswith("\t"): r.append((t,l[1:]))
    return r
row={};chk={}
for p in glob.glob("docs/debate/agents/*/items.md"):
    n=p.split("/")[-2]
    for t,l in blame(p):
        m=re.match(r"\|?\s*(P\d+\.\d+\.\d+)\s*\|",l)
        if m: row.setdefault(m[1],[]).append((n,t,l))
for p in glob.glob("docs/debate/agents/*/check.md"):
    n=p.split("/")[-2]
    for t,l in blame(p):
        m=re.match(r"\|?\s*(P\d+\.\d+\.\d+)\s*\|\s*(ok|weaker|wrong)\b",l)
        if m: chk.setdefault(m[1],[]).append((t,n,m[2],l))
bad=[];nochk=0
for i in D:
    if i not in A or i not in row: continue
    r=[x for x in row[i] if A[i]["t"][:60] in x[2]] or row[i]; tr=max(x[1] for x in r)
    c=[x for x in chk.get(i,[]) if x[2]=="ok"]
    if not c: nochk+=1; continue
    tc=max(x[0] for x in c)
    if tr>tc+60: bad.append((A[i]["by"],i,time.strftime("%H:%M",time.localtime(tc)),time.strftime("%H:%M",time.localtime(tr)),A[i]["t"][:120]))
print("ticked:",len(D),"| no ok line in any check file:",nochk,"| row changed after its last ok:",len(bad))
for b in sorted(bad): print(*b,sep=" | ")
