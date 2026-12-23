#!/bin/bash
# one talk with the Colab machine at a time (two at once cut each other off)
exec 9> /tmp/claude-1000/s/314614984985/scratchpad/fast/lock; flock -w 170 9 || { echo "the line to the card is busy"; exit 9; }
exec timeout 150 colab "$@" 9>&-
