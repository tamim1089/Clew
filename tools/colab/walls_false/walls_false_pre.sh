# walls agent: own folder with real folders for the made-up house tests, no card, no scans
set -e; D=/content/walls_false; mkdir -p $D/sim $D/data/oneside $D/results/oneside/around/v9
for q in sim data/oneside results/oneside/around/v9; do [ "$(readlink -f $D/$q)" = "$D/$q" ] || { echo "$q leads elsewhere, stopped"; exit 1; }; done
cp -r /content/clew/sim/. $D/sim/; cd $D; sha256sum sim/lab/lines5_{family,joint,false_split,which_split}.py sim/lab/{up_subtract,scan_small,lines4_echo}.py sim/hard_numbers.json | cut -c1-16,65-; uptime; nproc; python3 -c "import numpy, scipy; print(numpy.__version__, scipy.__version__)"; mkdir -p /content/out/results/oneside/around/v9/split
touch $D/ready; echo END
