import numpy as np
J=lambda v:6.9+20*np.log10(np.sqrt((v-0.1)**2+1)+v-0.1)
for f in (1.6,3.2,4.8):
    l=0.3/f
    print(f,[(h,round(float(J((h-1.959)*np.sqrt(4/(l*3.08)))),1)) for h in (2.0,2.3,2.8,3.2)])
