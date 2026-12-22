#!/bin/bash
# Screenshots of app/villa.html on a laptop (1440 px) and a phone (390 px). Usage: tools/slot.sh tools/shot_villa.sh <out folder, full path> "<villa> <villa>..." <radar|real|both>...
O=$1; L=$2; shift 2; T=$((8100 + RANDOM % 800)); cd "$(dirname "$0")/../app" || exit 1
python3 -m http.server $T --bind 127.0.0.1 >/dev/null 2>&1 & P=$!; trap 'kill $P' EXIT; sleep 1
B=$(ls -d ~/.cache/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell | tail -1)
for V in $L; do for w in "$@"; do for s in 1440,900 390,844; do
  timeout 60 "$B" --no-sandbox --use-angle=swiftshader --enable-unsafe-swiftshader --hide-scrollbars --window-size=$s --virtual-time-budget=8000 --enable-logging=stderr --screenshot="$O/${V}_${w}_${s%,*}.png" "http://127.0.0.1:$T/villa.html?villa=$V&view=$w" 2>&1 | grep -E 'CONSOLE|written' | grep -v 'GL Driver' | head -4
done; done; done
