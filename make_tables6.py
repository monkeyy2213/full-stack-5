"""Таблицы задания 6 из results_part6.json:  python3 -I make_tables6.py results_part6.json"""
import json
import sys

NAMES = {
    "v1-desktop-css": "1. Десктоп, готовый css",
    "v2-adaptive-css": "2. Адаптив, готовый css",
    "v3-desktop-less": "3. Десктоп, less.js",
    "v4-adaptive-less": "4. Адаптив, less.js",
}
VP = {"desktop": "окно 1920×1080 (десктоп)", "mobile": "окно 390×844 (телефон)"}


def cell(m, d):
    return "%s ± %s" % (str(m["median"]).replace(".", ","), str(m["std"]).replace(".", ","))


def main(path):
    d = json.load(open(path, encoding="utf-8"))
    print("Браузер:", d["browser"], "\n")
    for key, cells in d["data"].items():
        sc, vp = key.split("|")
        n = d["runs"][sc]
        print("### Сценарий %s: %s; %s (%d прогонов, медиана ± σ, мс)\n" % (sc, d["scenarios"][sc], VP[vp], n))
        print("| Вариант | DOM-дерево (DOMContentLoaded) | Стили применены (less.js) | Первый оформленный кадр | load | Все ресурсы загружены | JS, мс (CPU) | Стили+раскладка, мс (CPU) |")
        print("|---|---|---|---|---|---|---|---|")
        for v, name in NAMES.items():
            c = cells[v]
            less = "less" in v
            print("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
                name, cell(c["dcl"], 0), cell(c["stylesReady"], 0) if less else "—", cell(c["styledFrame"], 0),
                cell(c["load"], 0), cell(c["netDone"], 0), str(c["script_ms"]["median"]).replace(".", ","),
                str(round(c["style_ms"]["median"] + c["layout_ms"]["median"], 1)).replace(".", ",")))
        b = {v: cells[v]["bytes"] for v in NAMES}
        print()


if __name__ == "__main__":
    main(sys.argv[1])
