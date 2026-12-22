#!/bin/bash
# Run a command file on the Colab machine next to the scans. Usage: tools/people_v3_gpu.sh put <file> <remote path> | run <script file> <seconds to wait> | get <remote path> <file>
cd "$(dirname "$0")/.."; case $1 in
 put) timeout 200 colab upload -s clew $2 $3 2>&1 | tail -1;;
 get) timeout 200 colab download -s clew $2 $3 2>&1 | tail -1;;
 run) echo "switched off 22 Dec 07:40: ctl.sh belongs to the lead, use tools/colab/job.sh people_<what>.sh"; exit 1;;
esac
