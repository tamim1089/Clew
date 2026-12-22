"""Write results/figures/gallery/index.html from the pictures in its folders. Usage: python3 tools/gallery.py"""
import glob, os, re, struct, time, html
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results/figures/gallery"); os.chdir(R)
SAY = {"radar": "what the radar found", "real": "the real villa", "both": "radar and real villa together"}
RANK = {"best": ("best of the ten test villas", 0), "middle": ("middle one", 1), "worst": ("worst one", 2), "people": ("with the people search", 3), "upper_floor": ("upper floor", 4)}
SHEET = {"phones": "Phone pictures next to each other", "p": "Working sheet 1", "q": "Working sheet 2", "f": "Working sheet 3", "test_G47_G54": "Wall test, villas G47 to G54: version 4 and the real walls", "test_G301_G302": "Wall test, villas G301 and G302", "test_G47_G50": "Doors and furniture test, villas G47 to G50"}
PARTS = [("final", "Best, middle and worst test villa, people, upper floor", "Made at 07:28 and 07:33. Radar on the left, real villa on the right."), ("new", "New look", "Made between 06:08 and 06:15."), ("before", "Old look", "Made between 05:57 and 06:00, to compare."), ("sheets", "Working sheets", "Several pictures in one, used by the page agent to check its work.")]
def size(f): return struct.unpack(">II", open(f, "rb").read(24)[16:24])
def name(f):
    b = os.path.basename(f)[:-4]; m = re.match(r"(?:(best|middle|worst|people|upper_floor)_)?(G\d+)(?:_(radar|real|both))?_(1440|390)$", b)
    if not m: return SHEET.get(b, b), (9, b)
    r, v, w, s = m.groups(); on = "laptop" if s == "1440" else "phone"
    return f"Villa {v}, {RANK[r][0] if r else SAY[w]}, {on}", (RANK[r][1] if r else 0, s != "1440", int(v[1:]), w or "")
out, n = [], 0
for d, title, note in PARTS:
    F = sorted(glob.glob(d + "/*.png"), key=lambda f: name(f)[1]); out.append(f"<h2>{title}</h2><p>{note}</p><div class=g>")
    for f in F: w, h = size(f); t = html.escape(name(f)[0]); out.append(f'<a href="{f}" data-t="{t}"><img src="{f}" width={w} height={h} alt="" loading=lazy><span>{t}</span></a>'); n += 1
    out.append("</div>")
page = """<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Clew pictures, night of 22 December</title>
<style>body{margin:0 auto;max-width:1400px;padding:24px 16px;background:#f7f2ea;color:#1c1a17;font:17px/1.45 system-ui,sans-serif}h1{font-size:28px;font-weight:600;margin:0 0 4px}h2{font-size:21px;font-weight:600;margin:36px 0 0}p{margin:2px 0 14px}
.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:20px 16px}.g a{color:inherit;text-decoration:none}.g img{display:block;width:100%;height:210px;object-fit:contain;background:#efe7da}.g span{display:block;margin-top:6px}a:focus-visible,button:focus-visible{outline:3px solid #1c1a17;outline-offset:2px}
dialog{border:0;padding:0;margin:0;width:100vw;height:100vh;height:100dvh;max-width:none;max-height:none;background:#f7f2ea;color:inherit}dialog[open]{display:flex;flex-direction:column}#t{padding:10px 16px;min-height:26px}#v{flex:1;min-height:0;display:flex}#v img{width:100%;height:100%;object-fit:contain}nav{display:flex;gap:8px;padding:10px 16px}button{font:inherit;color:inherit;background:none;border:1px solid #1c1a17;padding:10px 18px;min-height:44px}</style>
<h1>Clew pictures</h1><p>COUNT pictures of simulated villas, collected at TIME. Click one to enlarge it, then use the arrow keys.</p>
BODY
<dialog aria-label="Picture"><div id=t></div><div id=v><img alt=""></div><nav><button id=b>Previous</button><button id=n>Next</button><button id=c>Close</button></nav></dialog>
<script>const A=[...document.querySelectorAll('.g a')],D=document.querySelector('dialog'),I=D.querySelector('img'),T=document.getElementById('t');let k=0;
function show(i){k=(i+A.length)%A.length;I.src=A[k].href;I.alt=A[k].dataset.t;T.textContent=A[k].dataset.t+' ('+(k+1)+' of '+A.length+')';if(!D.open)D.showModal()}
A.forEach((a,i)=>a.onclick=e=>{if(e.ctrlKey||e.metaKey)return;e.preventDefault();show(i)});document.getElementById('b').onclick=()=>show(k-1);document.getElementById('n').onclick=()=>show(k+1);document.getElementById('c').onclick=()=>D.close();
D.onclose=()=>A[k].focus();D.onkeydown=e=>{if(e.key=='ArrowRight')show(k+1);if(e.key=='ArrowLeft')show(k-1)};if(location.hash)show(+location.hash.slice(1)-1)</script></html>"""
open("index.html", "w").write(page.replace("COUNT", str(n)).replace("TIME", time.strftime("%H:%M")).replace("BODY", "\n".join(out))); print(n, "pictures ->", R + "/index.html")
