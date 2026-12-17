import sys, tempfile
from pathlib import Path
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent)); import server6
srv, port = server6.start(Path(__file__).parent / "site")
V = ["v1-desktop-css", "v2-adaptive-css", "v3-desktop-less", "v4-adaptive-less"]
tmp = Path(tempfile.mkdtemp(prefix="t6_"))
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path="/opt/pw-browsers/chromium")
    for vp in ((1920, 1080), (390, 844)):
        shots = {}
        for v in V:
            ctx = b.new_context(viewport={"width": vp[0], "height": vp[1]})
            pg = ctx.new_page()
            pg.goto("http://127.0.0.1:%d/%s.html" % (port, v), wait_until="load")
            pg.wait_for_function("window.__timingDone===true")
            pg.evaluate("document.body.lastElementChild.remove()")
            f = tmp / ("%s_%d.png" % (v, vp[0]))
            pg.screenshot(path=str(f), full_page=True)
            shots[v] = Image.open(f).convert("RGB")
            print(vp, v, shots[v].size, "scrollW", pg.evaluate("document.documentElement.scrollWidth"))
            ctx.close()
        base = shots["v2-adaptive-css"]
        for v in V:
            im = shots[v]
            if im.size != base.size:
                print(" ", v, "размер отличается", im.size, base.size); continue
            d = ImageChops.difference(im, base)
            print(" ", v, "отличий от v2:", sum(1 for p in d.getdata() if p != (0, 0, 0)))
    b.close()
