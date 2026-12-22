"""NIST (Stone, NISTIR 6055) measured one-way loss, dB, from its printed regression polynomials (decimal transmission, f in GHz; a tables 0.5-2 GHz, c tables 3-8 GHz). Measured by others; the text file is the paper already saved in results/. Run: ... ant_nist.py"""
import re, numpy as np
T = open("results/oneside/around/people/colab_copy/paper_texts/nist6055.txt").read().splitlines()
T = [re.sub(r"-?(?: ?[0-9.Ee+-] ){5,}[0-9]", lambda m: " " + m.group(0).replace(" ", "") + " ", l) for l in T]     # some numbers are printed letter by letter
C = {}
for l in T:
    m = re.match(r"\s*([A-Z][A-Z0-9]+[LH])(?:_?\w*)?\s+Decimal\s+(.*)", l)
    if m:
        nums = re.findall(r"-?\s?\d+\.?\s?\d*(?:e-?\d+)?", m.group(2))[:8]
        nums = [float(x.replace(" ", "")) for x in nums]
        if len(nums) >= 8 and m.group(1) not in C: C[m.group(1)] = nums[:7]
# column tables: a line of curve names (each name followed by "NAME + sigma"), then rows M0..M9 with three numbers per curve
for i, l in enumerate(T):
    if re.match(r"\s*M0\s", l):
        head = []
        for j in range(i - 1, i - 6, -1):
            head = re.findall(r"\b([A-Z]{1,3}\d[0-9A-Z]*[LH])\b(?!\s*[+-])", T[j])
            if head: break
        rows = []
        for k in range(i, i + 14):
            m = re.match(r"\s*M(\d)\s+(.*)", T[k])
            if m and int(m.group(1)) == len(rows):
                v = [float(x) for x in re.findall(r"-?\d+\.\d+(?:[Ee][+-]?\d+)?", m.group(2))]
                if len(v) != 3 * len(head): break
                rows.append(v)
        for n, name in enumerate(head):
            if head.count(name) > 1: name = ["D25L", "D50L", "D625L"][n] if name.startswith("D25") else name     # the drywall table prints one name three times
            if len(rows) >= 7 and name not in C: C[name] = [r[3 * n] for r in rows]
def db(name, f): 
    k = name + ("L" if f < 2.5 else "H")
    if k not in C: return None
    t = sum(c * f ** i for i, c in enumerate(C[k])); return -20 * np.log10(t) if 0 < t < 1.2 else None
if __name__ == "__main__":
    print("parsed", len(C), "curves")
    for n in ("B1", "B2", "CB1", "CB2", "C18", "C28", "C38", "C48", "C58", "C68", "C78", "C88", "C84", "RC881", "RC882", "RE1", "D25", "D50", "D625", "G25", "G50", "G75", "L15D", "L60D", "L15W", "L60W"):
        print(n, {f: (None if db(n, f) is None else round(float(db(n, f)), 1)) for f in (1.0, 2.0, 3.2, 5.0)})
