# Задание 6: влияние адаптивности и less-препроцессора на скорость страницы

Сайт — результат контрольного задания 4 (лендинг Take, flexbox + LESS).

## Структура

```
site/                      папка для загрузки на хостинг (GitHub Pages)
  v1-desktop-css.html      1. только десктоп, css скомпилирован из less заранее
  v2-adaptive-css.html     2. адаптивная версия, css скомпилирован заранее
  v3-desktop-less.html     3. только десктоп, less компилируется в браузере (less.js)
  v4-adaptive-less.html    4. адаптивная версия, less компилируется в браузере
  css/desktop.css          css десктоп-версии (все @media удалены, скомпилировано lessc)
  css/style.css            css адаптивной версии (скомпилировано lessc; то же, что в задании 4)
  less/desktop.less        less десктоп-версии (из style.less удалены все блоки @media)
  less/style.less         less адаптивной версии (исходник из задания 4)
  js/less.min.js           less.js 4.x (в боевом варианте можно подключать с CDN)
  js/timing.js             скрипт замеров: DOMContentLoaded, load, первый кадр
  img/, fonts/             общие ресурсы
build_site.py              собирает site/ из папки задания 4 (удаляет @media, компилирует less)
server6.py                 локальный сервер с gzip (как на GitHub Pages)
bench6.py                  автозамеры (Playwright + Chromium)
make_tables6.py            таблицы из results_part6.json
check_visual.py            проверка, что все варианты рисуют одно и то же
results_part6.json/.csv      статистика замеров;  runs_part6.jsonl — все отдельные прогоны
Отчет_задание6.docx        отчёт (лежит рядом с архивом)
```

## Как выложить на GitHub Pages

1. Создайте репозиторий (например, `take-task6`), загрузите в него содержимое папки `site/` (кнопка Add file → Upload files, перетащите все файлы и папки).
2. Settings → Pages → Source: *Deploy from a branch*, ветка `main`, папка `/ (root)` → Save.
3. Через минуту сайт откроется по адресу `https://<логин>.github.io/take-task6/v1-desktop-css.html` (и так же для v2…v4).

## Как измерить у себя

Откройте каждую из четырёх страниц на хостинге: в левом нижнем углу появится плашка с временем
DOMContentLoaded, load, готовности стилей и первого кадра, полный набор — в консоли (`[timing]`) и в `window.__timing`.
Откройте DevTools → Network → «Disable cache», перезагрузите страницу 10–20 раз, возьмите медиану.
Для проверки мобильной версии включите режим адаптивного дизайна (Ctrl+Shift+M в Firefox, Ctrl+Shift+M в Chrome) и выберите узкий экран.

## Автозамеры

```
npm i less@4 && pip install playwright
python3 build_site.py
python3 check_visual.py
python3 bench6.py 30 12
python3 make_tables6.py results_part6.json
```
