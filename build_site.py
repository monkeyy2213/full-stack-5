"""Собирает папку site/ с четырьмя вариантами сайта из задания 4 (для задания 6).

  v1-desktop-css.html    только десктоп, css скомпилирован из less заранее
  v2-adaptive-css.html   адаптивная версия, css скомпилирован заранее
  v3-desktop-less.html   только десктоп, less компилируется в браузере (less.js)
  v4-adaptive-less.html  адаптивная версия, less компилируется в браузере (less.js)
"""
import re
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = Path("/home/claude/task4")
OUT = HERE / "site"


def strip_media(text):
    """Удаляет все блоки @media (в том числе вложенные в правила) вместе с содержимым."""
    out, i, n = [], 0, len(text)
    while i < n:
        if text.startswith("//", i):
            j = text.find("\n", i)
            j = n if j < 0 else j
            out.append(text[i:j]); i = j; continue
        if text.startswith("/*", i):
            j = text.find("*/", i) + 2
            out.append(text[i:j]); i = j; continue
        if text.startswith("@media", i):
            j = text.index("{", i)
            depth = 1; j += 1
            while depth:
                c = text[j]
                if c == "{": depth += 1
                elif c == "}": depth -= 1
                j += 1
            # убрать пустую строку-отступ перед блоком
            while out and out[-1].endswith(("  ", " ")) and out[-1].strip() == "":
                out.pop()
            i = j
            while i < n and text[i] in " \t": i += 1
            if i < n and text[i] == "\n": i += 1
            continue
        out.append(text[i]); i += 1
    return "".join(out)


def lessc(src, dst):
    subprocess.run([str(HERE / "node_modules/.bin/lessc"), str(src), str(dst)], check=True)


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "less").mkdir(parents=True)
    (OUT / "css").mkdir()
    (OUT / "js").mkdir()
    for d in ("img", "fonts"):
        shutil.copytree(SRC / d, OUT / d)

    full = (SRC / "less/style.less").read_text(encoding="utf-8")
    (OUT / "less/style.less").write_text(full, encoding="utf-8")
    desk = strip_media(full)
    assert "@media" not in re.sub(r"//[^\n]*|/\*.*?\*/", "", desk, flags=re.S)
    (OUT / "less/desktop.less").write_text(desk, encoding="utf-8")

    lessc(OUT / "less/style.less", OUT / "css/style.css")
    lessc(OUT / "less/desktop.less", OUT / "css/desktop.css")
    shutil.copy(HERE / "node_modules/less/dist/less.min.js", OUT / "js/less.min.js")
    shutil.copy("/home/claude/task5/part1/timing.js", OUT / "js/timing-src.js")  # исходник для справки
    shutil.copy(HERE / "timing6.js", OUT / "js/timing.js")
    (OUT / "js/timing-src.js").unlink()

    base = (SRC / "index.html").read_text(encoding="utf-8")
    link = '<link rel="stylesheet" href="css/style.css">'
    assert link in base
    head_timing = '<script src="js/timing.js"></script>\n'
    variants = {
        "v1-desktop-css.html": '<link rel="stylesheet" href="css/desktop.css">',
        "v2-adaptive-css.html": link,
        "v3-desktop-less.html": '<link rel="stylesheet/less" type="text/css" href="less/desktop.less">\n'
                                '<script>less = { env: "production" };</script>\n<script src="js/less.min.js"></script>',
        "v4-adaptive-less.html": '<link rel="stylesheet/less" type="text/css" href="less/style.less">\n'
                                 '<script>less = { env: "production" };</script>\n<script src="js/less.min.js"></script>',
    }
    for name, repl in variants.items():
        html = base.replace(link, repl)
        html = html.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + head_timing.strip(), 1)
        (OUT / name).write_text(html, encoding="utf-8")
    print("ok", sorted(p.name for p in OUT.iterdir()))


main()
