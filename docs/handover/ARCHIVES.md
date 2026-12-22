# What came home from the Colab machine on 22 December 2026

The files are in `data/oneside/colab_home/`. Git ignores that folder, so copy it by hand if you move to another computer. Each file was tested after the download.

| File | What is in it |
|---|---|
| `small.tgz` | the code as it ran on Colab (`clew/sim`), all job scripts and their logs, the traces of the false echoes |
| `shell.tgz` | the scans of G502 without inner walls (the "visible shell" test) |
| `p4s3.tgz` | the four path files that every current people number is built on (`paths_G501_0`, `paths_G501_1`, `paths_G502_0`, `paths_G502_1`) |
| `p4.tgz` | older people runs |
| `shell2.tgz` | the last shell scan (G502 east with measuring errors), finished at 16:14, not scored |
| `seed43.tgz` | a second look at G503 back with another random seed |
| `raw501.tgz` to `raw505.tgz` | the raw scans of the five villas made with the repaired simulator, all antenna rows except the foot row. About 55 minutes of card time per villa |
| `rawfoot.tgz` | the foot rows of the same villas |
| `raw.sha256` | checksums of the raw scans. Check with `.venv/bin/python tools/colab/verify_home.py raw501 raw502 raw503 raw504 raw505 rawfoot` |

The exact code that made these scans is also in `docs/handover/code_that_made_the_scans.tgz`. The laptop copy of `sim/villa.py` is newer: it can also load H villas of other widths. For G501 to G505 both versions give the same walls, garden walls, furniture and outline (checked 22 December, 16:16).

To use a raw scan: `tar xzf data/oneside/colab_home/raw502.tgz -C data/oneside`.

**Checked at 16:22:** all 70 raw scans match the checksums made on Colab, the other packs can be read, and all 898 result files from Colab are in `results/`. The Colab machine was then stopped. Lost with it: old ray tests of the people agent over 3 MB, work caches of the walls agent, and `/content/wide_trace`, which held no result.
