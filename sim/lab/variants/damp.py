# Ant: outer and garden block walls very damp, 8 dB extra loss once through 200 mm instead of this villa's drawn value (G502: 2.0 dB). Inner walls stay dry.
# Both places must change: HB_SIG (rays) and HARD_INFO damp_db (hollow block table). Changing HB_SIG alone cancels out in H_hollow, which is what gets scored.
I = V.HARD_INFO
for q in ("bnd", "out"): V.HB_SIG[q] = V.HB_SIG[q] * (I["block_db"] + 8.0) / (I["block_db"] + I["damp_db"])
I["damp_db"] = 8.0
