#!/usr/bin/env python3
"""render.py BEAT.html DURATION OUT.mp4   |   render.py BEAT.html 0 x --still T1 a.png T2 b.png"""
import sys, os, subprocess, shutil
from playwright.sync_api import sync_playwright
W, H, FPS = 1080, 1920, 30
CHROME = os.environ.get("CHROME") or shutil.which("google-chrome") or shutil.which("chromium")
def main():
    html, dur, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    stills = sys.argv[sys.argv.index("--still") + 1:] if "--still" in sys.argv else []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=["--disable-gpu", "--font-render-hinting=none"])
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        pg.goto("file://" + os.path.abspath(html)); pg.wait_for_function("typeof window.render === 'function'")
        pg.evaluate("document.fonts.ready")
        if stills:
            for t, png in zip(stills[::2], stills[1::2]):
                pg.evaluate(f"render({float(t)})"); pg.screenshot(path=png)
            b.close(); return
        tmp = out[:-4] + ".tmp.mp4"
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg",
              "-framerate", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
              "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
        for f in range(round(dur * FPS)):
            pg.evaluate(f"render({f / FPS})"); ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
        ff.stdin.close(); rc = ff.wait(); b.close()
        if rc != 0: sys.exit(f"ffmpeg failed ({rc})")
        os.replace(tmp, out)
if __name__ == "__main__": main()
