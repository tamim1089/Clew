"""Checks the raw scans in the packs at home against the checksums made on Colab. usage: verify_home.py raw501 raw502 ..."""
import hashlib, sys, tarfile
D = "data/oneside/colab_home/"; want = dict(reversed(l.split()) for l in open(D + "raw.sha256"))
for n in sys.argv[1:]:
    ok = bad = other = 0
    with tarfile.open(D + n + ".tgz", "r|gz") as t:
        for m in t:
            if not m.isfile() or not m.name.endswith(".npz"): continue
            h, f = hashlib.sha256(), t.extractfile(m)
            while b := f.read(1 << 20): h.update(b)
            k = m.name.split("/")[-1]
            if k not in want: other += 1; print(n, "no checksum:", k)
            elif want[k] == h.hexdigest(): ok += 1
            else: bad += 1; print(n, "DIFFERENT:", k)
    print(n, ok, "scans equal,", bad, "different,", other, "without checksum")
