#!/bin/bash
# Brings every finished scan home with plain downloads only (3 s each). No code runs on the machine for it, so a busy or hung control line can't stop it.
#   tools/colab/fetch_files.sh <work folder>      reads the queue's log /content/q2.txt; says one line per finished or failed job
cd "$(dirname "$0")/../.."; W=$1; mkdir -p "$W"; miss=0; touch "$W/said.txt"
get() { timeout -k 3 60 colab download -s clew "$1" "$2" > /dev/null 2>&1; }
while true; do
  if ! get /content/q2.txt "$W/q2.new"; then miss=$((miss + 1)); [ $miss = 4 ] && echo "$(date +%T) the card has not answered 4 times"; sleep 20; continue; fi
  miss=0; mv "$W/q2.new" "$W/q2.txt"
  grep -E "home:|FAILED" "$W/q2.txt" | while read -r t line; do
    grep -qxF "$t $line" "$W/said.txt" && continue
    if [[ $line == home:\ G* ]]; then
      job=${line#home: }; job=${job%,*}; set -- $job; tag=""
      for w in "${@:3}"; do case $w in noin|lf|low|drone|seed43|rays16m|over|over2|z[0-9][0-9]_[0-9][0-9]) tag+="_$w";; *) tag+="_v_$w";; esac; done
      n="raw_hollow_$1_$2_far20_pole_back10$tag.npz"
      if [ ! -s "results/neon/$n" ]; then
        [ "$(df --output=avail -k results | tail -1)" -lt 400000 ] && { echo "$(date +%T) NOT FETCHED, disk under 0.4 GB: $n"; echo "$t $line" >> "$W/said.txt"; continue; }
        get "/content/clew/results/neon/$n" "$W/part.npz" && python3 -m zipfile -t "$W/part.npz" > /dev/null 2>&1 && mv "$W/part.npz" "results/neon/$n" || { echo "$(date +%T) not home yet, trying again: $n"; continue; }
      fi
      echo "$(date +%T) home: $n"
    else
      case $line in *wolf_height_cat*) get /content/clew/results/neon/wolf_people/height_cat.txt results/neon/wolf_people/height_cat.txt;; *wolf_low*) get /content/clew/results/neon/wolf_people/low.txt results/neon/wolf_people/low.txt;; *wolf_exact*) get /content/clew/results/neon/wolf_people/exact.txt results/neon/wolf_people/exact.txt;; *lynx_window*) get /content/clew/log/alone.txt results/neon/lynx_window.txt;; *strength*) get /content/clew/results/neon/wolf_people/strength.txt results/neon/wolf_people/strength.txt;; *seal_card*) get /content/clew/results/neon/seal_card.txt results/neon/seal_card.txt;; esac
      echo "$(date +%T) on the card: $line"
    fi
    echo "$t $line" >> "$W/said.txt"
  done
  sleep 20
done
