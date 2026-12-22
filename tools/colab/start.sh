#!/bin/bash
# Start (or restart) a Colab L4 session with the simulator and the job list. Usage: tools/colab/start.sh <jobs file> [workers]
cd "$(dirname "$0")/../.."; T=$(mktemp -d); tar czf $T/clew.tgz sim/*.py sim/*.json sim/lab/*.py tools/colab/*.py
c() { timeout 200 colab "$@" 2>&1 | grep -vE '^\s*$|[│╭╰]' | tail -3; }
colab sessions 2>&1 | grep -q '\[clew\]' || { COLAB_CLI_REQUEST_TIMEOUT=90 setsid nohup colab new -s clew --gpu L4 > $T/new.log 2>&1 < /dev/null; tail -2 $T/new.log; }
chk() { echo 'import importlib.metadata as m; print("VERSION", m.version("sionna-rt"), m.version("drjit"), m.version("mitsuba"))' | timeout 60 colab exec --timeout 50 -s clew 2>&1 | grep -o 'VERSION [0-9].*'; }
for i in 1 2 3 4 5 6; do chk && break; c install -s clew sionna-rt==2.2.1; sleep 5; done; [ -n "$(chk)" ] || { echo "simulator not installed, stopping"; exit 1; }
c upload -s clew $T/clew.tgz /content/clew.tgz; c upload -s clew "$1" /content/jobs.txt
tools/colab/deploy.sh ${2:-6}
