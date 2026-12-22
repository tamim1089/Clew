#!/bin/bash
# Follow-up work on every villa as its scans land: soft door-height maps, soft upstairs maps with the frozen upstairs score (once), soft foot maps, page export. Usage: tools/after_maps.sh <seconds>
cd "$(dirname "$0")/.."; END=$(($(date +%s) + $1)); O=results/oneside/around/v3; M=data/colab_sides; S=data/err/soft0; export PYTHONPATH=$PWD/sim:$PWD/sim/lab HARD=1 OMP_NUM_THREADS=1; R="nice -n 19 taskset -c 0-2 .venv/bin/python -W ignore"
have() { local v=$1 d=$2 m; shift 2; for m in "$@"; do [ -s "$d/spray_${v}_h_${m}_cf0.3_rep.bin" ] || return 1; done; }
soft() { local v=$1 m; shift; have $v $S "$@" && return 0; MAPS="$*" JOBS=3 RPX=0 STX=0 VCX=0 CFX=0 CF_LABEL=0.3 tools/err_sides.sh soft0 0 0 0 $v > /dev/null 2>&1; for m in "$@"; do rm -f data/err/raw/walk_A_bnd_h_${m}_v$v.npz; done; have $v $S "$@"; }
front() { [ ${1#G} -lt 100 ] && echo data/pc1 || echo data/colab; }
hash() { [ "$(sha256sum sim/lab/lines_up.py | cut -c1-16)" = "$(grep -oE 'lines_up.py [0-9a-f]{16}' $O/PREDICTIONS_up_G101_G110.md | head -1 | cut -c13-)" ]; }
while [ $(date +%s) -lt $END ]; do did=0
  for v in G{41..46} G{101..120}; do
    if have $v $M westlow eastlow backlow && ! have $v $S westlow eastlow backlow; then soft $v westlow eastlow backlow && echo "$(date +%T) $v door-height maps" && did=1; fi
    if [ ${v#G} -gt 100 ] && [ ! -s $O/$v.up3 ] && have $v $M westup eastup backup frontup && soft $v westup eastup backup; then
      hash || { echo "$(date +%T) the upstairs rule changed after it was frozen, stopped"; exit 1; }
      UPCUT=1 VILLA=$v $R sim/lab/lines_up.py score $(front $v) $M $S > $O/$v.tmpu && mv $O/$v.tmpu $O/$v.up3; UPCUT=1 VILLA=$v $R sim/lab/house_plan3.py $(front $v) $M 1 > $O/$v.up2; echo "$(date +%T) $v upstairs scored"; did=1; fi
    if [ ${v#G} -gt 110 ] && [ -s $O/$v.v3 ] && ! have $v $S westfoot eastfoot backfoot; then soft $v westfoot eastfoot backfoot && echo "$(date +%T) $v foot maps" && did=1; fi
  done; [ $did = 0 ] && sleep 20; done
