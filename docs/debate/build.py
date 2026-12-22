"""Numbers the problem list and writes PROBLEMS.md and the browsable page. Run: python3 docs/debate/build.py"""
import glob, html, os
here = os.path.dirname(os.path.abspath(__file__)); md, page, total = [], [], 0
files = sorted(glob.glob(here + "/problems/p*.txt"))
for n, f in enumerate(files, 1):
    part = item = 0; count = 0; title = q = s = ""; body = []; hb = []
    for line in open(f, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line: continue
        if line.startswith("## "):
            part += 1; item = 0
            if hb: hb.append("</ol></details>")
            body.append(f"\n### P{n}.{part} {line[3:]}\n"); hb.append(f'<details><summary>P{n}.{part} {html.escape(line[3:])} <span class="c"></span></summary><ol>')
        elif line.startswith("# "): title = line[2:]
        elif line.startswith("? "): q = line[2:]
        elif line.startswith("! "): s = line[2:]
        else:
            item += 1; count += 1; i = f"P{n}.{part}.{item}"
            body.append(f"- {i} {line}"); hb.append(f'<li id="{i}"><b>{i}</b> {html.escape(line)}</li>')
    hb.append("</ol></details>"); total += count
    md.append(f"\n## P{n}. {title}\n\n**Question:** {q}\n\n**Today:** {s}\n\n{count} items.\n" + "\n".join(body))
    page.append(f'<section><h2>P{n}. {html.escape(title)}</h2><p>{html.escape(q)}</p><p><b>Today:</b> {html.escape(s)}</p><p class="n"><span class="c"></span>{count} items in {part} parts</p>{"".join(hb)}</section>')
open(here + "/PROBLEMS.md", "w", encoding="utf-8").write(f"# Clew: every problem and its parts\n\n{len(files)} problems, {total} items. An item is a thing to explain, check, use or rule out. Ideas in the list are not checked facts. Point to an item by its number, for example P2.4.7.\n" + "\n".join(md) + "\n")
css = "body{margin:0;background:#faf7f0;color:#1d1b18;font:17px/1.5 system-ui,sans-serif}main{max-width:820px;margin:auto;padding:20px 18px 80px}h1{font-size:28px;font-weight:600;margin:.2em 0}h2{font-size:22px;font-weight:600;margin:0 0 .3em}section:first-of-type{border:0}section+section{border-top:1px solid #cfc8ba;}section{padding:26px 0 14px}p{margin:.35em 0}summary{cursor:pointer;padding:9px 0;font-weight:500}ol{list-style:none;margin:0 0 12px;padding:0}li{padding:4px 0}li b{font-weight:500;color:#9a3d12;display:inline-block;min-width:5.6em}label{display:block;margin:14px 0 4px}input{font:inherit;width:100%;box-sizing:border-box;padding:11px;border:1px solid #8d8678;border-radius:6px;background:#fff;color:inherit}.hide{display:none}li{display:grid;grid-template-columns:5.4em 1fr}li b{min-width:0}li.hide{display:none}li i{grid-column:2;font-style:normal}li.ok b::before{content:'\\2713';position:absolute;margin-left:-1.15em}main{padding-left:34px}.f{display:flex;gap:9px;align-items:center;margin:12px 0}.f input{width:20px;height:20px;margin:0}"
js = """const q=document.querySelector('#q'),o=document.querySelector('output'),only=document.querySelector('#only'),A=s=>[...document.querySelectorAll(s)];let last='';
const n=A('li').length;
function show(){const t=q.value.trim().toLowerCase();let c=0;A('section').forEach(s=>{let any=0;s.querySelectorAll('details').forEach(d=>{let k=0;d.querySelectorAll('li').forEach(l=>{const h=(!t||l.textContent.toLowerCase().includes(t))&&(!only.checked||l.classList.contains('ok'));l.classList.toggle('hide',!h);k+=h});d.classList.toggle('hide',!k);if(t||only.checked)d.open=k>0;any+=k});s.classList.toggle('hide',!any);c+=any});o.textContent=t?c+' items found':''}
q.oninput=show;only.onchange=()=>{if(!only.checked&&!q.value)A('details').forEach(d=>d.open=false);show()};
async function marks(){try{const r=await fetch('problems_done.json',{cache:'no-store'});const x=await r.text();if(x===last)return;const D=JSON.parse(x);last=x;A('li').forEach(l=>{const w=D[l.id];l.classList.toggle('ok',!!w);let i=l.querySelector('i');if(w){if(!i)i=l.appendChild(document.createElement('i'));i.textContent='Solved: '+w}else if(i)i.remove()});const k=e=>e.querySelectorAll('li.ok').length;A('details').forEach(d=>{const m=k(d);d.querySelector('.c').textContent=m?'('+m+' of '+d.querySelectorAll('li').length+' solved)':''});A('section').forEach(s=>{s.querySelector('.n .c').textContent=k(s)+' solved of '});document.querySelector('#sum').textContent=k(document)+' of '+n+' solved';show()}catch(e){document.querySelector('#sum').textContent='The ticks did not load. Is the server running?'}}
marks();setInterval(marks,10000)"""
open("/home/hex/ai-bridge/problems.html", "w", encoding="utf-8").write(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Clew problems</title><style>{css}</style><main><h1>Clew: {len(files)} problems, {total} items</h1><p id="sum"></p><label for="q">Search all items</label><input id="q" type="search" placeholder="door, damp, lying"><output for="q"></output><label class="f"><input id="only" type="checkbox">Show only solved items</label>{"".join(page)}</main><script>{js}</script></html>')
print(len(files), "problems", total, "items")
import subprocess, sys; subprocess.run([sys.executable, here + "/tick.py"], check=True)   # ticks live in done.txt, the page reads them every 10 s
