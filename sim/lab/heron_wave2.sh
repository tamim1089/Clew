#!/bin/sh
# Heron wave 2: render app/live.html (unchanged; a copy gets one measuring line) at 1440x900, and print it to PDF. Usage: heron_wave2.sh OUTDIR
set -e
cd "$(dirname "$0")/../.."
O=$1; mkdir -p "$O"
sed 's#</body>#<script>setTimeout(()=>{document.title="H="+document.documentElement.scrollHeight+" W="+document.documentElement.scrollWidth+" inner="+innerWidth+"x"+innerHeight},1500)</script></body>#' app/live.html > "$O/live.html"
C="google-chrome --headless=new --disable-gpu --allow-file-access-from-files --hide-scrollbars --user-data-dir=$O/prof --virtual-time-budget=4000"
timeout 40 $C --window-size=1440,${H:-900} --dump-dom "file://$O/live.html" 2>/dev/null | grep -o "<title>[^<]*</title>"
timeout 40 $C --window-size=1440,900 --screenshot="$O/live1440.png" "file://$O/live.html" 2>/dev/null
timeout 40 $C --no-pdf-header-footer --print-to-pdf="$O/live.pdf" "file://$O/live.html" 2>/dev/null
pdfinfo "$O/live.pdf" | grep Pages
pdftoppm -r 60 -gray -png "$O/live.pdf" "$O/grey"
ls "$O" | grep png
