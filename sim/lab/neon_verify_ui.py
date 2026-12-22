"""Verify app/villa.html visually on phone (390x844) and laptop (1440x900) via headless Chrome.
Starts a local HTTP server in app/, captures screenshots, and stops the server cleanly.
"""
import os, sys, time, subprocess, threading, http.server, socketserver

APP_DIR = "/home/hex/Clew/app"
OUT_DIR = "/home/hex/Clew/results/neon/ui_shots"
CHROME = "/usr/bin/google-chrome-stable"

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=APP_DIR, **kw)
    def log_message(self, *a):
        pass

def snap(url, w, h, out_png):
    cmd = [
        CHROME, "--headless=new", "--no-sandbox", "--disable-gpu-sandbox",
        "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
        "--hide-scrollbars", f"--window-size={w},{h}",
        "--virtual-time-budget=6000", f"--screenshot={out_png}", url
    ]
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=30)
    ok = os.path.exists(out_png) and os.path.getsize(out_png) > 5000
    print(f"  [{'OK' if ok else 'FAIL'}] {w}x{h} {url} -> {out_png} ({os.path.getsize(out_png) if os.path.exists(out_png) else 0} B)", flush=True)
    return ok

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    villas = sys.argv[1].split(",") if len(sys.argv) > 1 else ["G502", "G503"]
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    try:
        for v in villas:
            snap(f"http://127.0.0.1:{port}/villa.html?villa={v}&view=radar", 1440, 900, f"{OUT_DIR}/{v}_laptop_radar.png")
            snap(f"http://127.0.0.1:{port}/villa.html?villa={v}&view=both",  1440, 900, f"{OUT_DIR}/{v}_laptop_both.png")
            snap(f"http://127.0.0.1:{port}/villa.html?villa={v}&view=radar",  390, 844, f"{OUT_DIR}/{v}_phone_radar.png")
            snap(f"http://127.0.0.1:{port}/villa.html?villa={v}&view=radar&angle=top", 390, 844, f"{OUT_DIR}/{v}_phone_top.png")
    finally:
        httpd.shutdown()
        httpd.server_close()

if __name__ == "__main__":
    main()
