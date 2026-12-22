"""Which run is the odd one out in ray_check? Every run against every other, dB under the loudest inner echo and under the face, per metre of depth; then where the odd one sits (sender, receiver, depth). Simulated."""
import numpy as np, itertools
from scipy.signal.windows import blackmanharris
C0=299792458.; z=np.load("results/neon/ray_check.npz"); tx,rx,f,dist=(z[f"pole|{q}"] for q in("tx","rx","freqs","dist")); dist=float(dist); Z=np.arange(-.3,16.,.02)
R={r:z[f"pole|{r}|H"] for r in("base","8M 43","2M 42","2M 43","1M 42")}
def each(H):
    w=blackmanharris(len(f)); n=8192; dL=C0/(n*(f[1]-f[0])); P=np.fft.ifft(H*(w/w.mean()),n=n,axis=1); P=np.abs(P)**2
    d0=np.sqrt((rx[:,0]-tx[:,0])**2+(rx[:,2]-tx[:,2])**2+(2*dist)**2); i=((d0[:,None]+2*Z[None])/dL)%n
    return np.take_along_axis(P,i.astype(int)%n,1)
B=each(R["base"]).mean(0); ref=B[Z>=.6].max(); face=B[(Z>=-.15)&(Z<=.25)].max(); db=lambda x:10*np.log10(x+1e-30)
print("loudest inner",round(db(ref/face),1),"under face"); E=[(-.15,.25)]+[(max(.6,a),a+1) for a in range(0,14)]
print("".ljust(20)+" ".join(f"{a:5.0f}" for a,_ in E))
for a,b in itertools.combinations(R,2):
    D=each(R[a]-R[b]).mean(0)/face; print(f"{a} - {b}".ljust(20)+" ".join(f"{db(D[(Z>=lo)&(Z<hi)].max()):5.0f}" for lo,hi in E))
print("level itself".ljust(20)+" ".join(f"{db(B[(Z>=lo)&(Z<hi)].max()/face):5.0f}" for lo,hi in E))
for lo,hi in((8,9),(9,10),(6,7)):
    m=(Z>=lo)&(Z<hi); D=each(R["base"]-R["2M 42"])[:,m]; k=np.argsort(-D.max(1))[:8]
    print(lo,hi,"worst pairs (tx y z, rx y z, depth, dB under face):",[(round(tx[i,1],2),round(tx[i,2],1),round(rx[i,1],2),round(rx[i,2],1),round(Z[m][D[i].argmax()],2),round(db(D[i].max()/face))) for i in k])
