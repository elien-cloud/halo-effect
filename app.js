/* Halo · Philanthropy flow — navigation controller (vanilla, no deps) */
(function () {
  function init() {
    var app = document.getElementById('app');
    if (!app) return setTimeout(init, 50);
    var screens = Array.prototype.slice.call(app.querySelectorAll('.screen'));
    var byId = {};
    screens.forEach(function (s) { byId[s.dataset.screen] = s; });
    var menu = document.getElementById('menu');
    var ORDER = screens.map(function (s) { return s.dataset.screen; });

    var current = null, history = [];

    // scale the 336x728 artboard to fill the safe area of the device
    function fit() {
      var st = app.querySelector('.stage');
      if (!st) return;
      var w = st.clientWidth, h = st.clientHeight;
      if (!w || !h) return;
      var s = Math.min(w / 336, h / 728);
      s = Math.max(0.5, Math.min(s, 1.8));
      document.documentElement.style.setProperty('--s', s.toFixed(4));
    }

    function show(id, opts) {
      opts = opts || {};
      if (!byId[id]) return;
      if (current && current !== id && opts.push !== false) history.push(current);
      screens.forEach(function (s) { s.classList.toggle('active', s.dataset.screen === id); });
      current = id;
      // reset scroll of the now-active screen
      var sc = byId[id].querySelector('[style*="overflow"]');
      byId[id].scrollTop = 0;
      highlightMenu();
      // some screens replay entrance animations: re-trigger by reflow
    }
    function back() {
      if (history.length) show(history.pop(), { push: false });
    }
    function openMenu() {
      if (!menu) return;
      menu.hidden = false;
      var drawer = menu.querySelector('div[style*="width:250px"]');
      if (drawer) { drawer.classList.remove('drawer-anim'); void drawer.offsetWidth; drawer.classList.add('drawer-anim'); }
      highlightMenu();
    }
    function closeMenu() { if (menu) menu.hidden = true; }

    function highlightMenu() {
      if (!menu) return;
      menu.querySelectorAll('[data-action^="goto:"]').forEach(function (el) {
        var t = el.getAttribute('data-action').slice(5);
        el.classList.toggle('menu-item-active', t === current);
      });
    }

    // quantity stepper (screen 09)
    var qty = 100;
    function fmtK(n) {
      if (n >= 1000) { var k = n / 1000; return '$' + (k % 1 === 0 ? k : k.toFixed(0)) + 'k'; }
      return '$' + n;
    }
    function renderQty() {
      var q = document.getElementById('qty'); var r = document.getElementById('raise');
      if (q) q.textContent = qty;
      if (r) r.textContent = fmtK(Math.round(qty * 850)) + '–' + fmtK(Math.round(qty * 3000));
    }

    // event delegation
    document.addEventListener('click', function (e) {
      var el = e.target.closest('[data-action]');
      if (!el) return;
      var a = el.getAttribute('data-action');
      if (a === 'back') { e.preventDefault(); back(); }
      else if (a === 'open-menu') { e.preventDefault(); openMenu(); }
      else if (a === 'close-menu') { e.preventDefault(); closeMenu(); }
      else if (a.indexOf('goto:') === 0) {
        e.preventDefault();
        var wasMenu = menu && !menu.hidden;
        closeMenu();
        show(a.slice(5));
      }
      else if (a.indexOf('step:') === 0) {
        e.preventDefault();
        qty = Math.max(10, qty + parseInt(a.slice(5), 10) * 10);
        renderQty();
      }
      else if (a === 'select') {
        var group = el.closest('[data-group]');
        if (group && group.dataset.group) {
          group.querySelectorAll('[data-action="select"]').forEach(function (s) { s.classList.remove('is-sel'); });
        }
        el.classList.toggle('is-sel');
      }
    }, false);

    // icons
    function icons() {
      if (window.lucide && window.lucide.createIcons) {
        try {
          window.lucide.createIcons();
          document.querySelectorAll('button[aria-label="Open menu"] svg').forEach(function (s) { s.setAttribute('stroke-width', '1.5'); });
        } catch (e) {}
      } else { return setTimeout(icons, 60); }
    }

    fit();
    window.addEventListener('resize', fit);
    window.addEventListener('orientationchange', function () { setTimeout(fit, 200); });
    [60, 200, 500, 1000].forEach(function (ms) { setTimeout(fit, ms); });

    show('01-home', { push: false });
    history = [];
    renderQty();
    icons();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();

  // ----- service worker: offline cache + auto-update on new deploy -----
  if ('serviceWorker' in navigator) {
    window.addEventListener('load', function () {
      var hadController = !!navigator.serviceWorker.controller;
      var refreshing = false;
      navigator.serviceWorker.addEventListener('controllerchange', function () {
        if (!hadController || refreshing) return;  // skip the very first install
        refreshing = true;
        window.location.reload();
      });
      navigator.serviceWorker.register('sw.js').catch(function () {});
    });
  }
})();
