"""Blind prediction for Crane's two openings repeated on two floors. No scans."""
import sys,os
sys.path.insert(0,'sim')
os.environ.update(VILLA='G503',HARD='1')
import numpy as np
from astra_door import integral,C
from astra_tm import stack
import hollow as H
f=np.linspace(1.6,4.8,201)
R=27.38
k=2*np.pi*f/C
L,p=H.draw('in','G503',0)
rb=stack(L,f*1e9,p['period'],[0],6,False)[0][:,0]
e,sig,_=H.V.CUSTOM['door_wood']
n=np.sqrt(e+1j*sig/(2*np.pi*8.8541878128e-12*f*1e9))
r=(1-n)/(1+n)
rw=r*(1-np.exp(2j*k*n*.04))/(1-r*r*np.exp(2j*k*n*.04))*np.exp(-2j*k*.02)
phase=np.exp(-2j*np.outer(k,np.arange(-.2,.36,.02)))
grid=np.arange(0,15.001,.1)
z=k[:,None]/R
def horizontal(a,b):return integral(b-grid,z)-integral(a-grid,z)
full=horizontal(1,13)
air=horizontal(4,5)+horizontal(8,9)
leaf=horizontal(8.02,8.98)
heights=[1.2,1.5,4.1,5.9]
def echo(h,g):
    def vertical(a,b):
        def part(t):return integral(b-t,k/R)-integral(a-t,k/R)
        return part(h)+2*g*np.exp(1j*k*h*h/R)*part(0)+g*g*part(-h)
    A=rb*vertical(0,7)
    B=-rb*(vertical(0,2.1)+vertical(3.5,5.6))
    D=rw*(vertical(.01,2.09)+vertical(3.51,5.59))
    return (A[:,None]*full+B[:,None]*air+D[:,None]*leaf)*(k*np.blackman(len(k)))[:,None]
regions=[np.arange(a,b+.01,.1) for a,b in [(4.15,4.85),(8.15,8.85),(5.6,7.4)]]
X=np.concatenate(regions)
for length in [.45,4,8]:
    dx=grid[None,:]-X[:,None]
    u=abs(2*dx/length)
    w=np.where(u>1,0,np.where((u<.5)|(length<1),1,.5+.5*np.cos(2*np.pi*(u-.5))))
    phasewalk=np.exp(-1j*z[:,None,:]*dx**2)*w/w.sum(1)[:,None]
    for h in heights:
        vals=[]
        for g in [0,-1,1]:
            a=(phasewalk*echo(h,g)[:,None,:]).sum(-1)
            m=np.stack([np.median(s,axis=0) for s in np.split(abs(a.T@phase),[8,16])])
            v=m[:,np.argmax(m[2])]
            vals.extend(20*np.log10(v[2]/v[:2]))
        print('calculated L h',length,h,'open shut dB pairs, no ground / mirror minus / mirror plus',np.round(vals,1),flush=True)
