"""Fox: how many independent numbers can a walk hold about a 1.2 x 1.2 m patch? 2D point-scatterer model, calculated.
Antennas 1 m from the house wall, patch centre 4 m behind it (5 m from the walk). No shadows, no noise model: thresholds are dB under the strongest mode."""
import numpy as np,sys
c=3e8
g=np.arange(-.6,.6,.028); X,Y=np.meshgrid(g,g); P=np.c_[X.ravel(),Y.ravel()]
def sides(n,step=.1,f=None,W=15.,D=11.4,rows=None):
    cen=np.array([0.,0.]); u=np.arange(-W/2,W/2+1e-9,step)
    A=[np.c_[u,np.full_like(u,-5.)]]
    if n==4:
        v=np.arange(-D/2,D/2+1e-9,step)
        A+= [np.c_[u,np.full_like(u,6.4)],np.c_[np.full_like(v,-8.5),v],np.c_[np.full_like(v,8.5),v]]
    A=np.vstack(A); R=np.linalg.norm(A[:,None,:]-P[None],axis=2)
    G=np.zeros((len(P),len(P)),complex)
    for fk in f:
        M=(np.exp(-4j*np.pi*fk/c*R)/R**2).astype(np.complex64); G+=M.conj().T@M
    ev=np.linalg.eigvalsh(G)[::-1]; ev=np.maximum(ev,0)/ev[0]
    return {d:int((ev>10**(-d/10)).sum()) for d in (10,20,30,40,60)}
k1,k2=4*np.pi*1.6e9/c,4*np.pi*4.8e9/c
for n,sec in [((1,2*np.arctan(7.5/5)),(4,2*np.pi))[int(sys.argv[1])]]:
    print(n,"side(s) formula: %.0f numbers"%(1.44*sec/2*(k2**2-k1**2)/(2*np.pi)**2))
    print(n,"side(s) modes above -X dB",sides(n,f=np.linspace(1.6e9,4.8e9,65)))
print("pixels of one range cell (4.7 cm) in the patch: %.0f"%(1.44/.047**2))
