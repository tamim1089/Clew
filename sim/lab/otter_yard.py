"""Otter. Back-of-envelope levels for things outside the house, and a few limits. CALCULATED, no ground doubling (+-6 dB), antennas a=1.0 m from the house.
All levels are dB against the outer wall echo (|G|=-10 dB hollow block). Inner wall to beat: -35 dB (G502 east, simulated)."""
import numpy as np
C=299792458.; a=1.0; G=10**(-10/20); lam=C/3.2e9; db=lambda p:10*np.log10(p)
def mirror_obj(s,sig): return db(sig*(2*a)**2*G**2/(4*np.pi*(2*a+s)**4))          # antenna-house-object-house-antenna, front beam
def direct_obj(s,sig,fb): return db(sig*(2*a)**2/(4*np.pi*s**4*G**2))-2*fb            # straight from behind
def mirror_wall(s,gs): return 20*np.log10(G*gs*2*a/(2*a+2*(a+s)))
plate=lambda A:4*np.pi*A**2/lam**2
cyl=lambda r,h,g=1.0:2*np.pi*r*h**2/lam*g**2
print("check: garden wall mirror, antennas 1.83 m, wall 2.08 m in front: %.1f dB (Sionna -25)"%(20*np.log10(G*10**(-10/20)*3.66/(3.66+4.16))))
objs=[("officer own body",0.3,1.0),("team member",2.0,1.0),("car side on",3.0,10**1.9),("car oblique mean",3.0,10**0.05),("car across street",12,10**1.9),("steel pole",3.0,cyl(.08,.7)),("palm trunk",3.0,cyl(.2,.7,.5)),
      ("bin, flat metal square on",1.5,plate(.6)),("gas bottle",0.5,cyl(.15,.6)),("ac unit face on",1.0,plate(.72)),("water tank",2.0,cyl(.6,.7,.8)),("bicycle or toy",1.5,1.0),("cat",1.5,0.05)]
print("object, m behind antennas, rcs m2 | by way of house wall | straight, front/back 20 dB | 40 dB | depth it shows at (mirror)")
for n,s,sig in objs: print(f"{n:26s} {s:4.1f} {sig:8.2f} | {mirror_obj(s,sig):6.0f} | {direct_obj(s,sig,20):6.0f} | {direct_obj(s,sig,40):6.0f} | {a+s:.1f} m")
for n,s,g in (("steel gate 1 m behind",1.0,1.0),("block wall 1 m behind",1.0,.32),("neighbour wall 3.15 m behind",3.15,.32),("across street 15 m",15.,.32)):
    print(f"flat {n}: mirror {mirror_wall(s,g):.0f} dB at depth {a+s:.1f} m")
print("bare metal plate right behind the antennas (8 cm): %.0f dB at depth %.2f m"%(20*np.log10(G*2*a/(4*(a+.08))),a+.08))
print("\nrain 50 mm/h at 5 GHz over 30 m: %.4f dB (ITU-R P.838-3)"%(0.0002162*50**1.6969*0.03))
for e,n in ((3,"dry ground"),(77,"water / soaked surface")): r=(np.sqrt(e)-1)/(np.sqrt(e)+1); print(f"{n}: flat reflection {20*np.log10(r):.1f} dB")
print("fold: tone step 8 MHz %.2f m, 4 MHz %.2f m"%(C/2/8e6,C/2/4e6))
print("range cell %.1f cm"%(C/2/3.2e9*100))
for f in (1.6e9,3.2e9,4.8e9): l=C/f; print(f"{f/1e9} GHz: cross range at 4 m, 65 deg beam {l/(4*np.tan(np.radians(32.5)))*100:.1f} cm; specular patch {2*np.sqrt(l*3/2):.2f} m across at 3 m; smooth if bumps < {l/8*1000:.0f} mm")
for s in (.001,.002,.005,.01): print(f"position error {s*1000:.0f} mm: signal at 4.8 GHz {-(4*np.pi*s*4.8e9/C)**2*4.343:.1f} dB")
print("walking 1 m/s: a quarter wave at 4.8 GHz takes %.0f ms"%(C/4.8e9/4/1*1000))
el=lambda t:min(12*(t/65)**2,30)
for h in (2.0,):
    t=np.degrees(np.arctan(h/a))
    for up in (10,20,30): print(f"tilt up {up} deg: ground corner at {t:.0f} deg down loses {2*(el(t+up)-el(t)):.0f} dB more, wall straight ahead {2*el(up):.1f} dB")
d=3.; D=np.hypot(d,3.)-np.hypot(d,1.); print(f"ground two-ray, antenna 2 m, target 1 m, 3 m away: path difference {D:.2f} m, a null every {C/D/1e6:.0f} MHz, {3.2e9/(C/D):.0f} nulls in our band")
for sp in (.0875,):
    for f in (3.2e9,4.8e9):
        x=C/f/sp; print(f"4 elements in 35 cm, {f/1e9} GHz: second beam at", f"{np.degrees(np.arcsin(x)):.0f} deg" if x<=1 else "none", "(beam straight ahead)")
for n,hz,out in (("balcony edge 1.5 m above, 0.5 m out",1.5,.5),("roof edge 5 m above",5.,.0)):
    print(f"{n}: slant echo shows at depth {np.hypot(a-out,hz)-a:.1f} m")
w=np.blackman(1)
from scipy.signal import windows as W
for nm,x in (("none",np.ones(401)),("Hann",W.hann(401)),("Blackman-Harris",W.blackmanharris(401))):
    F=np.abs(np.fft.fft(x,401*64)); F/=F[0]; i=1
    while F[i]<F[i-1]: i+=1
    print(f"{nm}: worst side echo {20*np.log10(F[i:len(F)//2].max()):.0f} dB, half-power width {2*np.argmax(F<0.707)/64*4.68:.1f} cm")
