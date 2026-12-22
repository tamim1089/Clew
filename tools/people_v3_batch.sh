#!/bin/bash
# Run a list of detector settings on the Colab GPU, fetch the results. Usage: tools/people_v3_batch.sh <batch name> <job file> [side by side]      job line: <output name> VAR=value ...   results -> results/oneside/around/people/v3/<batch>/
cd "$(dirname "$0")/.."; N=$1; R=$(mktemp -d); O=results/oneside/around/people/v3/$N; mkdir -p $O; cp $2 $R/$N.jobs; cp $2 $O/jobs.txt
tar czf $R/$N.tgz -C sim/lab $(cd sim/lab; ls people_v3*.py) -C $R $N.jobs; tools/people_v3_gpu.sh put $R/$N.tgz /content/p3/$N.tgz
cat > $R/go.sh <<X
cd /content/p3; mkdir -p $N; tar xzf $N.tgz -C $N; cp $N/*.py /content/clew/sim/lab/; source env.sh
cat > /content/p3/$N/one.sh <<'Y'
o=\$1; shift; [ -s data/oneside/around_people_\$(echo "\$*" | grep -oE 'VILLA=G[0-9]+' | cut -d= -f2).npz ] || { echo "\$o no trace"; exit; }
env "\$@" OUT3=/content/p3/$N/\$o.jsonl python -W ignore sim/lab/\$(echo "\$*" | grep -oE 'PROG=[a-z0-9_.]+' | cut -d= -f2 | grep . || echo people_v3.py) run > /content/p3/$N/\$o.log 2>&1 || echo "\$o FAILED \$(tail -1 /content/p3/$N/\$o.log)"
Y
setsid nohup bash -c "source /content/p3/env.sh; xargs -P${3:-2} -L1 bash /content/p3/$N/one.sh < /content/p3/$N/$N.jobs > /content/p3/$N/all.txt 2>&1; rm -f /content/p3/$N.out.tgz; tar czf /content/p3/$N.tmp.tgz -C /content/p3/$N . ; mv /content/p3/$N.tmp.tgz /content/p3/$N.out.tgz" > /dev/null 2>&1 &
rm -f /content/p3/$N.out.tgz; echo started
X
tools/people_v3_gpu.sh run $R/go.sh 90; END=$(( $(date +%s) + 2400 ))
while [ $(date +%s) -lt $END ]; do sleep 6; tools/people_v3_gpu.sh get /content/p3/$N.out.tgz $R/o.tgz >/dev/null; [ -s $R/o.tgz ] && tar xzf $R/o.tgz -C $O && { cat $O/all.txt; tail -qn1 $O/*.log; break; }; done; rm -r $R; echo "$(date +%T) $N back"
