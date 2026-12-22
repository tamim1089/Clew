# walls agent: made-up houses 3 and 9 (one from each half), 5 mm then exact; then one part of the switch run. One core, no card.
cd /content/walls_false || exit 1; [ -e ready ] || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=sim:sim/lab; O=/content/out/results/oneside/around/v9/split
for m in 5 0; do HOUSES=3,9 OUT=$O/false_${m}_3.pkl nice -n 10 python3 -W ignore sim/lab/lines5_false_split.py 12 $m -60; echo "exit $? mm $m"; date; done
SPOT=2.5 nice -n 10 python3 -W ignore sim/lab/lines5_which_split.py -60 5 > $O/which_3.txt 2>&1; echo "exit $?"; cut -c1-420 $O/which_3.txt; echo END
