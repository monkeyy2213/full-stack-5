/*
 * timing.js — замер скорости формирования DOM и отображения страницы (задание 6).
 * Подключается первым скриптом в <head>. Результат: window.__timing, консоль, плашка слева внизу.
 *
 *   dcl         — DOMContentLoaded: DOM-дерево построено (время мс от начала навигации);
 *   load        — событие load (все ресурсы страницы загружены);
 *   stylesReady — только для less.js: момент, когда less.js скачал .less, скомпилировал его и вставил
 *                 <style> (less.pageLoadFinished); для готового css равен 0 (стили подключены в <head>);
 *   styledFrame — первый кадр, когда DOM построен и стили применены (не ждёт картинки): момент, когда
 *                 пользователь впервые видит оформленную страницу;
 *   frame       — первый кадр, нарисованный ПОСЛЕ load и после готовности стилей (два requestAnimationFrame),
 *                 то есть момент, когда пользователь видит уже оформленную страницу;
 *   script      — суммарное время выполнения JS по счётчикам движка (задаёт менеджер замеров через CDP, не этот файл).
 */
(function () {
  'use strict';

  var t = { page: location.pathname.split('/').pop() };
  var loaded = false;
  var styled = false;
  var domReady = false;
  var styledScheduled = false;

  function round(x) { return Math.round(x * 100) / 100; }

  document.addEventListener('DOMContentLoaded', function () {
    t.dcl = round(performance.now());
    domReady = true;
    // less.js компилирует стили асинхронно: фиксируем момент, когда <style> вставлен в страницу
    if (window.less && window.less.pageLoadFinished) {
      window.less.pageLoadFinished.then(function () {
        t.stylesReady = round(performance.now());
        styled = true;
        maybeStyledFrame();
        maybeFrame();
      });
    } else {
      styled = true;
      t.stylesReady = 0;   // готовый css: стили подключены до построения DOM
      maybeStyledFrame();
    }
  });

  // первый кадр, когда DOM уже построен И стили применены (картинки могут ещё грузиться)
  function maybeStyledFrame() {
    if (!(domReady && styled) || styledScheduled) { return; }
    styledScheduled = true;
    requestAnimationFrame(function () {
      requestAnimationFrame(function () { t.styledFrame = round(performance.now()); });
    });
  }

  function maybeFrame() {
    maybeStyledFrame();
    if (!(loaded && styled)) { return; }
    requestAnimationFrame(function () {
      requestAnimationFrame(function () {
        t.frame = round(performance.now());
        finish();
      });
    });
  }

  window.addEventListener('load', function () {
    t.load = round(performance.now());
    loaded = true;
    maybeFrame();
  });

  function finish() {
    var paint = {};
    performance.getEntriesByType('paint').forEach(function (p) { paint[p.name] = p.startTime; });
    if (paint['first-contentful-paint']) { t.fcp = round(paint['first-contentful-paint']); }
    var tr = 0;
    performance.getEntriesByType('resource').forEach(function (r) { tr += r.transferSize || 0; });
    t.resources = performance.getEntriesByType('resource').length;
    t.bytes = tr;
    window.__timing = t;
    window.__timingDone = true;
    console.log('[timing]', JSON.stringify(t));
    var b = document.createElement('div');
    b.setAttribute('style', 'position:fixed;left:8px;bottom:8px;z-index:99999;padding:6px 10px;' +
      'font:12px/1.4 monospace;color:#fff;background:rgba(0,0,0,.8);border-radius:4px;');
    b.textContent = 'DOM (DOMContentLoaded): ' + t.dcl + ' мс | load: ' + t.load +
      ' мс | стили готовы: ' + t.stylesReady + ' мс | первый кадр: ' + t.frame + ' мс';
    document.body.appendChild(b);
  }
}());
