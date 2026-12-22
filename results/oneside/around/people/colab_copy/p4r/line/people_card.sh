#!/bin/bash
# people_card.sh <MiB needed> <command ...>: never stands in line for the card. Looks every 5 s; takes the lock only if nobody holds it, nobody waits for it and the memory is there; runs one part; then leaves the lock free for 30 s so that others get in.
need=$1; shift; L=/content/gpu_test.lock; room() { [ "$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1)" -ge "$need" ]; }
waits() { pgrep -f "^flock .*gpu_test\.lock" >/dev/null || pgrep -f "^flock [0-9]+$" >/dev/null; }
while :; do until room && ! waits; do sleep 5; done; ( flock -n 6 || exit 75; room || exit 75; "$@" 6>&- ) 6>$L; r=$?; [ $r = 75 ] || { sleep 30; exit $r; }; sleep 5; done
