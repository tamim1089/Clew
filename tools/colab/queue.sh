#!/bin/bash
# Fair GPU queue. Each agent has its own list, and the machine takes one job from each list in turn, so nobody can delay the others.
# Usage: tools/colab/queue.sh <villas|walls|reality|damp|doors|people|test> "west G501" "backfoot G501" ...     adds jobs at the end of that list
#        tools/colab/queue.sh refresh                                                                    writes the merged list again
#        tools/colab/queue.sh <list> replace "west G501" ...                                             replaces your own list
cd "$(dirname "$0")/../.."; exec 9>/tmp/clew_queue.lock; flock -w 90 9 || { echo "queue busy, try again"; exit 1; }
Q=$1; shift; [ "$Q" = refresh ] || case $Q in villas|walls|reality|damp|doors|people|test) ;; *) echo "unknown list $Q"; exit 1;; esac
timeout 60 colab ls -s clew /content/clew/data/oneside 2>/dev/null | grep -oE 'walk_A_bnd_h_[a-z0-9.]+_vG[0-9a-z_.]+\.npz|around_people_G[0-9]+\.npz' | sort -u > /tmp/clew_have.txt
python3 - "$Q" "$@" <<'PY'
import sys, os, re
q, new = sys.argv[1], sys.argv[2:]; D = "tools/colab/queues/"; names = ["villas", "walls", "reality", "damp", "doors", "people", "test"]; turns = {"villas": 5}   # five new villa scans for one of each agent
have = set(open("/tmp/clew_have.txt").read().split()); read = lambda n: [l.strip() for l in open(D + n + ".txt") if l.strip()] if os.path.exists(D + n + ".txt") else []
if q != "refresh":
    old = read(q)
    if new and new[0] == "replace": old, new = [], new[1:]
    for j in new:
        if not re.fullmatch(r"(people|[a-z]+) G\d+[a-z0-9_.]*", j): sys.exit(f"odd job line: {j!r}")
    open(D + q + ".txt", "w").write("\n".join(dict.fromkeys(old + new)) + "\n")
def done(j):
    s, v = j.split(); return (f"around_people_{v}.npz" in have) if s == "people" else all(f"walk_A_bnd_h_{m}_v{v}.npz" in have for m in (("pole", "boom") if s == "front" else (s,)))
L = {n: [j for j in read(n) if not done(j)] for n in names}; out = []
for i in range(max([len(l) for l in L.values()] + [0])):
    for n in names:
        t = turns.get(n, 1); out += [j for j in L[n][i * t:(i + 1) * t] if j not in out]
open("tools/colab/jobs.txt", "w").write("\n".join(out) + "\n"); print("waiting:", {n: len(l) for n, l in L.items()}, "| first:", out[:6])
PY
[ $? = 0 ] && timeout 60 colab upload -s clew tools/colab/jobs.txt /content/jobs.txt 2>&1 | tail -1
