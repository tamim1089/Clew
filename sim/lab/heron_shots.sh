#!/usr/bin/env bash
# Saves app/live.html as docs/pictures/live_view_20m_{1440,390}.png. Run from anywhere: bash sim/lab/heron_shots.sh
set -e; cd "$(dirname "$0")/../.."; T=$(mktemp -d); P="$PWD/app/live.html"; mkdir -p docs/pictures
C=(timeout 40 google-chrome --headless=new --disable-gpu --allow-file-access-from-files --hide-scrollbars --user-data-dir="$T/chr" --virtual-time-budget=1500)
"${C[@]}" --window-size=1440,900 --screenshot="$T/w.png" "file://$P" 2>/dev/null
echo "<body style='margin:0'><iframe scrolling=no src='file://$P' style='width:390px;height:1700px;border:0;display:block'></iframe>" > "$T/n.html"
"${C[@]}" --window-size=500,1700 --screenshot="$T/n.png" "file://$T/n.html" 2>/dev/null
python3 - "$T" <<'PY'
import sys
from PIL import Image, ImageChops
for src, dst, w in (("w.png", "docs/pictures/live_view_20m_1440.png", 1440), ("n.png", "docs/pictures/live_view_20m_390.png", 390)):
    im = Image.open(f"{sys.argv[1]}/{src}").convert("RGB"); im = im.crop((0, 0, w, im.height))
    box = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
    im.crop((0, 0, w, min(im.height, box[3] + 16))).save(dst, optimize=True); print(dst)
PY
rm -rf "$T"
