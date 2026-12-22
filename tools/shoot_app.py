"""Screenshots of the iPad page (app/index.html) at iPad and phone sizes, from saved live-replay frames.
Serve app/ first: python3 -m http.server 8765 --bind 127.0.0.1 --directory app
Usage: python3 tools/shoot_app.py <frame numbers...>   -> results/figures/app/app_<frame>_<w>x<h>.png (and a progress copy)"""
import os, sys, shutil, datetime
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results", "figures", "app"); PROG = os.path.join(ROOT, "results", "figures", "progress")
SIZES = [(1024, 768), (1194, 834), (1366, 1024), (390, 844)]
os.makedirs(OUT, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
    for fr in sys.argv[1:]:
        for w, h in SIZES:
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2 if w < 500 else 1)
            errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: m.type == "error" and errs.append(m.text))
            num, _, extra = fr.partition(":")              # "901:floor=1" adds query options to the frame
            tag = f"{int(num):03d}" + ("_" + extra.replace("=", "") if extra else "")
            pg.goto(f"http://127.0.0.1:8765/index.html?frame={num}" + ("&" + extra if extra else "")); pg.wait_for_timeout(3500)
            f = os.path.join(OUT, f"app_{tag}_{w}x{h}.png"); pg.screenshot(path=f)
            n = 1 + max(int(x[:3]) for x in os.listdir(PROG) if x[:3].isdigit())
            shutil.copy(f, os.path.join(PROG, f"{n:03d}_{datetime.datetime.now():%Y%m%d-%H%M%S}_app_{tag}_{w}x{h}.png"))
            print(f, "errors:", errs or "none"); pg.close()
    b.close()
