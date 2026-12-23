"""Calculated challenge match bound conditioned on challenge-independent traces."""
from math import comb,log10,pi
def at_most_one_error(p):
    return (1-p)**20+20*p*(1-p)**19
if __name__=='__main__':
    bound=64*sum(comb(20,k) for k in (0,1))/2**20
    print('calculated union false-match bound',bound)
    assert abs(bound-64*at_most_one_error(.5))<1e-12
    for p in [.005,.01,.05,.10,.20]:
        print('calculated per-pair miss, whole response success',p,at_most_one_error(p))
    # Required effective moving target area for an optimistic coherent burst.
    # EIRP -30 dBm, Rx 8 dBi, receiver NF 6 dB, noise at 290 K.
    for R in (24,27,38):
        lam=.299792458
        time=.25
        noise=10*log10(1.380649e-23*290*1000/time)+6
        for loss in (25,45.9,50):
            link=-30+8+20*log10(lam)-30*log10(4*pi)-40*log10(R)-loss
            need=10**((10+noise-link)/10)
            print('calculated R, two-wall loss, noise dBm, moving area for 10 dB m²',R,loss,round(noise,1),round(need,5))
