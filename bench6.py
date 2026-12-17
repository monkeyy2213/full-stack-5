"""Замеры задания 6: 4 варианта сайта x 2 размера окна x 2 сценария сети/CPU.

  python3 -I bench6.py 30 12     # прогонов в сценарии A и B
Результат: results_part6.json (статистика) и runs_part6.jsonl (все отдельные прогоны).
"""
import json
import statistics
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import server6  # noqa: E402

VARIANTS = [
    ("v1-desktop-css", "1. Десктоп, готовый css"),
    ("v2-adaptive-css", "2. Адаптив, готовый css"),
    ("v3-desktop-less", "3. Десктоп, less.js"),
    ("v4-adaptive-less", "4. Адаптив, less.js"),
]
VIEWPORTS = {"desktop": (1920, 1080), "mobile": (390, 844)}
SCENARIOS = {
    "A": dict(title="без ограничений (локальный сервер)", cpu=1, latency=0, down=0),
    "B": dict(title="мобильная сеть (RTT 150 мс, 1,6 Мбит/с) + CPU x4", cpu=4, latency=150, down=1.6e6 / 8),
}
METRICS = ["dcl", "stylesReady", "styledFrame", "load", "frame", "netDone", "script_ms", "style_ms", "layout_ms"]


def stats(xs):
    xs = sorted(xs)
    n = len(xs)
    return {"n": n, "median": round(statistics.median(xs), 1), "mean": round(statistics.mean(xs), 1),
            "std": round(statistics.pstdev(xs), 1), "min": round(xs[0], 1), "max": round(xs[-1], 1)}


def run_once(browser, url, vp, sc):
    ctx = browser.new_context(viewport={"width": vp[0], "height": vp[1]})
    page = ctx.new_page()
    cdp = ctx.new_cdp_session(page)
    cdp.send("Network.enable")
    cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
    cdp.send("Performance.enable")
    if sc["cpu"] > 1:
        cdp.send("Emulation.setCPUThrottlingRate", {"rate": sc["cpu"]})
    if sc["latency"]:
        cdp.send("Network.emulateNetworkConditions", {
            "offline": False, "latency": sc["latency"],
            "downloadThroughput": sc["down"], "uploadThroughput": 750e3 / 8})
    # когда завершилась загрузка последнего ресурса (включая картинки, запрошенные из css уже после load)
    net = {"t0": None, "last": 0.0, "pending": 0, "lastev": 0.0}

    def on_start(p):
        if net["t0"] is None:
            net["t0"] = p["timestamp"]
        net["pending"] += 1

    def on_end(p):
        net["pending"] -= 1
        net["last"] = max(net["last"], p["timestamp"])
        net["lastev"] = time.time()

    cdp.on("Network.requestWillBeSent", on_start)
    cdp.on("Network.loadingFinished", on_end)
    cdp.on("Network.loadingFailed", on_end)
    page.goto(url, wait_until="commit")
    page.wait_for_function("window.__timingDone === true", timeout=120000, polling=50)
    t = page.evaluate("window.__timing")
    deadline = time.time() + 60
    while time.time() < deadline and (net["pending"] > 0 or time.time() - net["lastev"] < 0.25):
        page.wait_for_timeout(25)
    t["netDone"] = round((net["last"] - net["t0"]) * 1000, 1)
    m = {x["name"]: x["value"] for x in cdp.send("Performance.getMetrics")["metrics"]}
    t["script_ms"] = round(m.get("ScriptDuration", 0) * 1000, 1)
    t["style_ms"] = round(m.get("RecalcStyleDuration", 0) * 1000, 1)
    t["layout_ms"] = round(m.get("LayoutDuration", 0) * 1000, 1)
    ctx.close()
    return t


def main():
    runs = {"A": int(sys.argv[1]) if len(sys.argv) > 1 else 30, "B": int(sys.argv[2]) if len(sys.argv) > 2 else 12}
    srv, port = server6.start(HERE / "site")
    base = "http://127.0.0.1:%d/" % port
    out = {"runs": runs, "scenarios": {k: v["title"] for k, v in SCENARIOS.items()}, "data": {}}
    raw = (HERE / "runs_part6.jsonl").open("w", encoding="utf-8")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        out["browser"] = "Chromium " + browser.version
        for sk, sc in SCENARIOS.items():
            for vk, vp in VIEWPORTS.items():
                run_once(browser, base + VARIANTS[0][0] + ".html", vp, sc)  # прогрев
                samples = {v: [] for v, _ in VARIANTS}
                for i in range(runs[sk]):
                    for v, _ in VARIANTS:  # чередуем варианты
                        t = run_once(browser, base + v + ".html", vp, sc)
                        samples[v].append(t)
                        raw.write(json.dumps(dict(scenario=sk, viewport=vk, variant=v, i=i, **t), ensure_ascii=False) + "\n")
                    raw.flush()
                cell = {}
                for v, name in VARIANTS:
                    cell[v] = {m: stats([r[m] for r in samples[v]]) for m in METRICS}
                    cell[v]["bytes"] = samples[v][0]["bytes"]
                    cell[v]["resources"] = samples[v][0]["resources"]
                    print(sk, vk, name, " ".join("%s=%s" % (m, cell[v][m]["median"]) for m in METRICS), flush=True)
                out["data"]["%s|%s" % (sk, vk)] = cell
        browser.close()
    (HERE / "results_part6.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("saved results_part6.json", flush=True)


if __name__ == "__main__":
    main()
