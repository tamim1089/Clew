import re,sys
t=re.sub(r"<[^>]+>"," ",open(sys.argv[1]).read()); t=re.sub(r"\s+"," ",t)
for pat in sys.argv[2:]:
    for m in list(re.finditer(pat,t))[:3]: print("--",pat,":",t[max(0,m.start()-350):m.start()+450])
