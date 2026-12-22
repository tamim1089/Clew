# read only: numbers of the check file next to the saved one
python3 -I - <<'P'
import json
a=[json.loads(l) for l in open("/content/out/results/oneside/around/people/v4/s3/sum/people_120_G501_0.jsonl")][:2]; b=[json.loads(l) for l in open("/content/p4r/check_old.jsonl")]
for x,y in zip(a,b):
    print("saved", [f[:3] for f in x["found"]]); print("new  ", [f[:3] for f in y["found"]])
    q=[(q/p) for u,v in zip(x["own"],y["own"]) for p,q in zip(u,v) if p>20]; print("echo of the bodies new/saved, lowest and highest", round(min(q),4), round(max(q),4), "of", len(q))
P
ps -eo pid,etimes,args | grep -E "gpu_test|people_v4|people_card|flock" | grep -v grep | cut -c1-150; nvidia-smi --query-gpu=memory.used,memory.free --format=csv,noheader; echo END
