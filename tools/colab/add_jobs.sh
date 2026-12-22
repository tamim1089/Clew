#!/bin/bash
# Put scan jobs at the front of the Colab queue, one writer at a time; jobs already listed move up, none is lost. Usage: tools/colab/add_jobs.sh "west G47" "east G47" ...
cd "$(dirname "$0")/../.."; exec 9>/tmp/clew_queue.lock; flock 9; cp tools/colab/jobs.txt /tmp/clew_jobs.bak
python3 - "$@" <<'PY'
import sys
p = "tools/colab/jobs.txt"; old = [l.strip() for l in open(p) if l.strip()]; new = list(dict.fromkeys(sys.argv[1:])); J = new + [j for j in old if j not in new]; open(p, "w").write("\n".join(J) + "\n"); print(len(old), "->", len(J), "jobs, first:", J[:4])
PY
timeout 30 colab upload -s clew tools/colab/jobs.txt /content/jobs.txt | tail -1
