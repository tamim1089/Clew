"""Synthetic ghost/wall coincidence, no data or plan. Complex spectra at garden plane."""
import numpy as np
C=.299792458

def remove(y,q):
    """y is garden-subtracted field, q is independently calibrated r_inside / t_roundtrip."""
    return y/(1+q*y)

def bound(ghost_db,wall_db):
    # First ghost at 2g. Amplitudes relative to house front.
    return (1-10**(-3/20))*10**((wall_db-ghost_db)/20)

def run(lo,hi,g):
    f=np.linspace(lo,hi,401)
    p=lambda d:np.exp(-4j*np.pi*f*d/C)
    # Scaled by first facade echo. q below includes that same scale.
    face=p(g)
    q=10**(-12/20)
    phases=np.exp(2j*np.pi*np.arange(32)/32)[:,None]
    err=0
    for strength in [-19,-32]:
        a=10**(strength/20)
        for offset in (None,0,1):
            target=face+phases*a*(0 if offset is None else p(2*g+offset))
            # Forward path by explicit sum over all echoes up to convergence.
            y=target.copy()
            for _ in range(40):
                y=target*(1+q*y)
            recovered=remove(y,q)
            err=max(err,np.max(abs(recovered-target)))
            assert err<.001
            if offset is None: continue
            delta=np.linspace(-.4,.4,81)
            kernel=np.stack([p(2*g+offset+d).conj() for d in delta],axis=1)
            response=abs((recovered-face)@kernel)/len(f)
            assert max(abs(delta[response.argmax(1)]))<.15
            assert max(abs(20*np.log10(response[:,40]/a)))<3
            if offset: continue
            for frac,mm in [(.03,0),(.1,0),(0,1),(0,5)]:
                z=remove(y,q*(1+frac)*p(mm/1000))
                ratio=abs((z-face)@kernel[:,40])/len(f)/a
                if g==2:
                    print('calculated',lo,hi,'GHz, wall dB',strength,'gain error, mm',frac,mm,
                          'wall dB change',np.round(20*np.log10([ratio.min(),ratio.max()]),2))
    print('calculated',lo,hi,'GHz gap',g,'m maximum exact error',err)
if __name__=='__main__':
    for wall in (-19,-32):
        print('calculated first ghost relative error limit',wall,bound(-12,wall))
    for band in [(.5,1.5),(1.6,4.8)]:
        for g in [2,6]: run(*band,g)
