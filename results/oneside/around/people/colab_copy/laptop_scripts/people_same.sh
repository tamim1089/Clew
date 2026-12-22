cd /content/clew; e=/content/p4r/e; for b in p0.5_16M_d6_s7 p0.8_4M_d6_s42 p0.5_16M_d8_s42; do nice -n 10 python3 -W ignore sim/lab/people_v4_same.py $e/p0.5_16M_d6_s42.npz $e/$b.npz; done; echo END
