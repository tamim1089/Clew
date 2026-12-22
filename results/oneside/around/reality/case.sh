#!/bin/bash
# one case from scan to score, both wall rules. Usage: case.sh G42 fixed clutter,chan,floor,heat,bands,fill
cd "$(dirname "$0")/../../../.."; results/oneside/around/reality/run.sh $1 $2 $3; tools/slot.sh results/oneside/around/reality/score4.sh $2 data/err/re_$2_strict data/err/re_$2_soft $1
