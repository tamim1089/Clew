import numpy as np
fs=4.0
for rpm in (95,200,250,290,350,400,850,900,1350):
    f=3*rpm/60; a=abs((f+fs/2)%fs-fs/2); r=rpm/60; ar=abs((r+fs/2)%fs-fs/2)
    print(f"{rpm} rpm: blade rate {f:.1f} Hz shows at {a:.2f} Hz = {60*a:.0f} a minute; shaft {r:.2f} Hz shows at {ar:.2f} Hz")
# officer behind radar, two way; reference: person 3 m ahead behind one outer wall (26 dB there and back)
for fb in (10,20,30):
    off=-40*np.log10(2)-2*fb; inside=-40*np.log10(3)-26
    print(f"front-to-back {fb} dB: officer 2 m behind is {off-inside:+.0f} dB against a person 3 m ahead behind the wall")
# two people with the same breathing rate within the 120 s resolution (0.5 a minute), rates normal SD 3 a minute
from math import erf,sqrt
print("chance", erf(0.5/(sqrt(2)*3*sqrt(2))))
# other 2.4 GHz senders: a neighbour's router 100 mW at 10 m behind one wall (15 dB), 20 MHz wide, against receiver noise (kT + 6 dB)
import numpy as np
rx = 20 - 20*np.log10(4*np.pi*10*2.44e9/3e8) - 15; over = rx - 10*np.log10(20e6) - (-174 + 6)
print(f"router in the receiver {rx:.0f} dBm, {over:.0f} dB over its noise; 10 % air time, not blanked: {over-10:.0f} dB; blanked during bursts: lose {-10*np.log10(.9):.1f} dB")
# low band 1.1 GHz against 3.2 GHz: block loss 9.7 against 13.0 dB one way (Badger), moving part goes as frequency squared, aperture as wavelength squared
print(f"wall gain {2*(13.0-9.7):.1f} dB, area of same-gain antenna +{20*np.log10(3.2/1.1):.1f} dB, chest phase -{20*np.log10(3.2/1.1):.1f} dB")
