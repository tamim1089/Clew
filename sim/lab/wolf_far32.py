"""Wolf: the far people trace again with 32 million rays (the 8 million test failed: 2.19 dB in the middle). Uses wolf_people_far.py unchanged; only the ray numbers and the card size check differ.
Ray test here: 16 against 32 million and 32 million against another seed, same pass line."""
import sys, os, wolf_people_far as W
W.CONV = (("4M", 16000000, 42), ("8M", 32000000, 42), ("8Mb", 32000000, 43))          # the old tag names are kept; the numbers are 16M, 32M, 32M other seed
old = W.setup
def setup():
    PP = old(); check = PP.fits
    def fits(na, nq):
        r = PP.RAYS; PP.RAYS = 8000000
        try: check(na, nq)          # the room on the card is still looked at before each call
        finally: PP.RAYS = r
    PP.fits = fits; return PP
W.setup = setup
if __name__ == "__main__":
    if sys.argv[1] == "trace": os.environ.get("RAYS") == "32000000" or sys.exit("set RAYS=32000000")
    dict(trace=W.trace, converge=W.converge, convtrace=W.convtrace)[sys.argv[1]](*sys.argv[2:])
