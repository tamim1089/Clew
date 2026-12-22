#!/bin/bash
# Run a script on the 12 cores of the Colab machine. Usage: tools/colab/job.sh <agent_name>_<what>.sh [code file under sim/ or results/ ...]
# The files are copied to the same place under /content/clew first. In the script: work in /content/clew, python3, all scans are in data/oneside, maps in /content/out/data/{colab_sides,colab,err/soft0}.
# Everything written under /content/out/data or /content/out/results comes home by itself within about a minute; the log comes to results/cpu_logs/<name>.log.
cd "$(dirname "$0")/../.."; S=$1; shift; n=$(basename "$S"); bash -n "$S" || exit 1
for f in "$@"; do timeout 60 colab upload -s clew "$f" "/content/clew/$f" 2>&1 | tail -1; done
timeout 60 colab upload -s clew "$S" "/content/cpu_jobs/$n" 2>&1 | tail -1
