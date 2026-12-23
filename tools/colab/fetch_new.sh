#!/bin/bash
# Brings every finished scan home as soon as it is done and says so in one line.   tools/colab/fetch_new.sh <colab wrapper> <work folder>
cd "$(dirname "$0")/../.."; C=$1; W=$2; mkdir -p "$W/in"; miss=0; said=""
while true; do
  ls results/neon | grep back10 | sed 's/^/"/;s/$/",/' | tr -d '\n' > "$W/have.txt"
  cat > "$W/pack.py" <<P
import subprocess as s, os, glob
have = {$(cat "$W/have.txt")}; os.chdir("/content/clew"); new = [f for f in sorted(glob.glob("results/neon/raw_hollow_*back10*.npz")) if os.path.basename(f) not in have] + [f for f in sorted(glob.glob("results/neon/wolf_people/*.txt") + glob.glob("results/neon/*_card*.txt"))]
if new: s.run(["tar", "czf", "/content/out.tgz", *new], check=True)
print("TEXT", " ".join(f"{os.path.basename(f)}:{os.path.getsize(f)}" for f in new if f.endswith("txt"))); print("NEW", " ".join(os.path.basename(f) for f in new if f.endswith("npz"))); print("LAST", s.run("grep -E 'home|FAILED' /content/q2.txt | tail -1; pgrep -fc fast_queue.py; grep -vc '^#' /content/q.txt; wc -l < /content/qdone.txt", shell=True, capture_output=True, text=True).stdout.replace("\n", " | "))
P
  o=$("$C" exec -s clew --timeout 60 -f "$W/pack.py" 2>&1); n=$(echo "$o" | sed -n 's/^NEW //p')
  if ! echo "$o" | grep -q "^LAST"; then miss=$((miss + 1)); [ $miss = 4 ] && echo "$(date +%T) the card has not answered 4 times: $(echo "$o" | tail -1 | cut -c1-200)"; sleep 30; continue; fi; miss=0
  x=$(echo "$o" | sed -n "s/^TEXT //p"); if [ -n "$n" ] || { [ -n "$x" ] && [ "$x" != "$had" ]; }; then had=$x
    rm -f "$W/out.tgz"; "$C" download -s clew /content/out.tgz "$W/out.tgz" > /dev/null 2>&1 && rm -rf "$W/in" && mkdir -p "$W/in" && tar xzf "$W/out.tgz" -C "$W/in" && (cd "$W/in" && find . -name "*.txt" -exec cp --parents {} "$OLDPWD" \;) && for f in $n; do [ -e "results/neon/$f" ] || mv "$W/in/results/neon/$f" results/neon/; done && echo "$(date +%T) home: $n $x"
  fi
  f=$(echo "$o" | grep -oE "(FAILED|home: !).*" | cut -c1-160); [ -n "$f" ] && [ "$f" != "$said" ] && { echo "$(date +%T) on the card: $f"; said=$f; }
  sleep 40
done
