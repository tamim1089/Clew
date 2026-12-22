# upper agent: puts one small scan copy where upper_turned_read.sh looks for it
o=/content/clew/results/oneside/around/turned_in; mkdir -p $o; cp /content/upper_G502_west.npz $o/tmp.npz && mv $o/tmp.npz $o/G502_west.npz; sha256sum $o/G502_west.npz | cut -c1-16; echo END
