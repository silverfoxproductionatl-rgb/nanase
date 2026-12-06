/* AIKAWA NANASE renewal proposal | shared card lightbox + UI | Silver Fox Production ATL, Inc. */
(function () {
  'use strict';
  var doc = document, root = doc.documentElement;
  root.classList.add('js');
  var EN = (root.lang || '').indexOf('en') === 0;
  var T = EN ? { close: 'Close', prev: 'Previous', next: 'Next', of: ' / ' } : { close: '閉じる', prev: '前へ', next: '次へ', of: ' / ' };
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var DUR = reduce ? 0 : 420;

  /* ---------- scroll lock that keeps the exact position ---------- */
  var lockY = 0, locks = 0;
  function lock() {
    if (locks++ > 0) return;
    lockY = window.scrollY || window.pageYOffset;
    var b = doc.body;
    b.style.position = 'fixed'; b.style.top = -lockY + 'px'; b.style.left = '0'; b.style.right = '0'; b.style.width = '100%';
  }
  function unlock() {
    if (--locks > 0) return; locks = 0;
    var b = doc.body;
    b.style.position = b.style.top = b.style.left = b.style.right = b.style.width = '';
    var prev = root.style.scrollBehavior; root.style.scrollBehavior = 'auto';
    window.scrollTo(0, lockY);
    root.style.scrollBehavior = prev;
  }

  /* ---------- mobile nav ---------- */
  var burger = doc.querySelector('.burger'), nav = doc.getElementById('gnav');
  if (burger && nav) {
    var setNav = function (open) {
      burger.setAttribute('aria-expanded', open ? 'true' : 'false');
      nav.classList.toggle('open', open);
      open ? lock() : unlock();
    };
    burger.addEventListener('click', function () { setNav(burger.getAttribute('aria-expanded') !== 'true'); });
    nav.addEventListener('click', function (e) { if (e.target.closest('a') && nav.classList.contains('open')) setNav(false); });
    doc.addEventListener('keydown', function (e) { if (e.key === 'Escape' && nav.classList.contains('open')) { setNav(false); burger.focus(); } });
    window.addEventListener('resize', function () { if (window.innerWidth > 900 && nav.classList.contains('open')) setNav(false); });
  }

  /* ---------- video facade (loads YouTube only on request) ---------- */
  doc.querySelectorAll('[data-yt]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var f = doc.createElement('iframe');
      f.src = 'https://www.youtube-nocookie.com/embed/' + btn.getAttribute('data-yt') + '?autoplay=1&rel=0';
      f.title = btn.getAttribute('aria-label') || 'YouTube';
      f.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture';
      f.allowFullscreen = true;
      btn.replaceWith(f);
    });
  });

  /* ---------- reveal ---------- */
  var rv = doc.querySelectorAll('.rv');
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    rv.forEach(function (el) { io.observe(el); });
  } else rv.forEach(function (el) { el.classList.add('in'); });

  /* ---------- lightbox ---------- */
  var cards = doc.querySelectorAll('.card[data-group]');
  if (!cards.length) return;

  var ico = {
    x: '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 2l12 12M14 2L2 14" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linecap="round"/></svg>',
    l: '<svg viewBox="0 0 18 18" aria-hidden="true"><path d="M11.5 3L5.5 9l6 6" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    r: '<svg viewBox="0 0 18 18" aria-hidden="true"><path d="M6.5 3l6 6-6 6" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
  };
  var lb = doc.createElement('div');
  lb.className = 'lb';
  lb.setAttribute('role', 'dialog'); lb.setAttribute('aria-modal', 'true'); lb.setAttribute('aria-labelledby', 'lb-title');
  lb.innerHTML = '<div class="lb-bg"></div><div class="lb-stage">' +
    '<button class="lb-nav lb-prev" type="button" aria-label="' + T.prev + '">' + ico.l + '</button>' +
    '<article class="lb-panel"><div class="lb-vis"></div><div class="lb-body"></div></article>' +
    '<button class="lb-nav lb-next" type="button" aria-label="' + T.next + '">' + ico.r + '</button>' +
    '<div class="lb-count" aria-live="polite"></div></div>';
  doc.body.appendChild(lb);
  var bg = lb.querySelector('.lb-bg'), stage = lb.querySelector('.lb-stage'), panel = lb.querySelector('.lb-panel'),
      vis = lb.querySelector('.lb-vis'), body = lb.querySelector('.lb-body'),
      prevB = lb.querySelector('.lb-prev'), nextB = lb.querySelector('.lb-next'), count = lb.querySelector('.lb-count');
  var closeB = doc.createElement('button');
  closeB.type = 'button'; closeB.className = 'lb-close'; closeB.setAttribute('aria-label', T.close); closeB.innerHTML = ico.x;

  var groups = {};
  cards.forEach(function (c) {
    var g = c.getAttribute('data-group');
    (groups[g] = groups[g] || []).push(c);
    var hit = c.querySelector('.hit');
    hit.addEventListener('click', function () { open(g, groups[g].indexOf(c)); });
    hit.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(g, groups[g].indexOf(c)); }
    });
  });

  var cur = { g: null, i: 0 }, isOpen = false, busy = false, returnFocus = null;

  function render() {
    var list = groups[cur.g], c = list[cur.i];
    var dv = c.querySelector('.d-vis'), db = c.querySelector('.d-body');
    vis.innerHTML = dv ? dv.innerHTML : '';
    vis.appendChild(closeB); // close button always sits on the card's visual, top right
    body.innerHTML = db ? db.innerHTML : '';
    var h = body.querySelector('h2'); if (h) h.id = 'lb-title';
    body.scrollTop = 0;
    vis.querySelectorAll('img').forEach(function (im) { im.draggable = false; });
    var many = list.length > 1;
    prevB.hidden = nextB.hidden = !many;
    prevB.disabled = cur.i === 0; nextB.disabled = cur.i === list.length - 1;
    prevB.style.opacity = cur.i === 0 ? .3 : ''; nextB.style.opacity = cur.i === list.length - 1 ? .3 : '';
    count.textContent = many ? (cur.i + 1) + T.of + list.length : '';
  }

  function open(g, i) {
    if (isOpen) return;
    cur.g = g; cur.i = i; isOpen = true;
    returnFocus = doc.activeElement;
    render(); lock();
    lb.classList.add('on');
    panel.style.transform = ''; panel.style.opacity = ''; bg.style.opacity = '';
    requestAnimationFrame(function () { requestAnimationFrame(function () { lb.classList.add('show'); }); });
    setTimeout(function () { closeB.focus({ preventScroll: true }); }, 30);
  }

  function close(viaSwipe, dy) {
    if (!isOpen) return;
    isOpen = false;
    if (viaSwipe) {
      panel.style.transition = 'transform ' + DUR + 'ms cubic-bezier(.2,.8,.2,1),opacity ' + DUR + 'ms';
      panel.style.transform = 'translateY(' + (Math.max(dy, 0) + window.innerHeight * .6) + 'px)';
      panel.style.opacity = '0';
    }
    lb.classList.remove('show');
    setTimeout(function () {
      lb.classList.remove('on');
      panel.style.transition = panel.style.transform = panel.style.opacity = ''; bg.style.opacity = '';
      unlock();
      var f = groups[cur.g][cur.i].querySelector('.hit');
      (f || returnFocus) && (f || returnFocus).focus({ preventScroll: true });
    }, DUR);
  }

  function go(dir, fromDx) {
    var list = groups[cur.g], ni = cur.i + dir;
    if (busy || ni < 0 || ni >= list.length) { snapBack(); return; }
    busy = true;
    var w = stage.offsetWidth;
    panel.style.transition = 'transform ' + (DUR * .6) + 'ms cubic-bezier(.4,0,.6,1),opacity ' + (DUR * .6) + 'ms';
    panel.style.transform = 'translateX(' + (-dir * w * 1.1) + 'px)';
    panel.style.opacity = '0';
    setTimeout(function () {
      cur.i = ni; render();
      panel.style.transition = 'none';
      panel.style.transform = 'translateX(' + (dir * w * 0.6) + 'px)';
      panel.offsetWidth; // reflow
      panel.style.transition = 'transform ' + DUR + 'ms cubic-bezier(.2,.8,.2,1),opacity ' + DUR + 'ms';
      panel.style.transform = ''; panel.style.opacity = '';
      setTimeout(function () { panel.style.transition = ''; busy = false; }, DUR);
    }, DUR * .6);
  }

  function snapBack() {
    panel.style.transition = 'transform ' + DUR + 'ms cubic-bezier(.2,.8,.2,1),opacity ' + DUR + 'ms';
    panel.style.transform = ''; panel.style.opacity = ''; bg.style.opacity = '';
    setTimeout(function () { panel.style.transition = ''; }, DUR);
  }

  prevB.addEventListener('click', function () { go(-1); });
  nextB.addEventListener('click', function () { go(1); });
  closeB.addEventListener('click', function () { close(); });
  lb.addEventListener('click', function (e) { if (e.target === lb || e.target === bg || e.target === stage) close(); });

  doc.addEventListener('keydown', function (e) {
    if (!isOpen) return;
    if (e.key === 'Escape') { e.preventDefault(); close(); }
    else if (e.key === 'ArrowRight') { e.preventDefault(); go(1); }
    else if (e.key === 'ArrowLeft') { e.preventDefault(); go(-1); }
    else if (e.key === 'Tab') { // focus trap
      var f = lb.querySelectorAll('button:not([hidden]):not([disabled]),a[href],[tabindex]:not([tabindex="-1"])');
      f = Array.prototype.filter.call(f, function (el) { return el.offsetParent !== null; });
      if (!f.length) return;
      var a = f[0], z = f[f.length - 1];
      if (e.shiftKey && doc.activeElement === a) { e.preventDefault(); z.focus(); }
      else if (!e.shiftKey && doc.activeElement === z) { e.preventDefault(); a.focus(); }
    }
  });

  /* ---- drag / swipe (touch + mouse) ---- */
  var d = null, suppressClick = false;
  var NOT_MOUSE = 'a,button,input,textarea,select,iframe,p,dd,dt,h2,li,span.k';
  function begin(x, y, target, src) {
    if (busy) return;
    d = { x0: x, y0: y, dx: 0, dy: 0, t0: Date.now(), axis: null, src: src, fromVis: !!target.closest('.lb-vis') };
  }
  function move(x, y, ev) {
    if (!d) return;
    d.dx = x - d.x0; d.dy = y - d.y0;
    if (!d.axis) {
      if (Math.abs(d.dx) < 8 && Math.abs(d.dy) < 8) return;
      if (Math.abs(d.dx) > Math.abs(d.dy)) d.axis = 'x';
      else if (d.dy > 0 && (d.fromVis || body.scrollTop <= 0)) d.axis = 'y';
      else { d.axis = 'none'; return; }
      panel.classList.add('dragging');
      if (d.src === 'mouse') root.style.userSelect = 'none';
    }
    if (d.axis === 'none') return;
    if (ev.cancelable) ev.preventDefault();
    var list = groups[cur.g];
    if (d.axis === 'x') {
      var dx = d.dx, edge = (dx > 0 && cur.i === 0) || (dx < 0 && cur.i === list.length - 1);
      if (edge) dx *= .3;
      panel.style.transform = 'translateX(' + dx + 'px) rotate(' + (dx * .012) + 'deg)';
      panel.style.opacity = String(1 - Math.min(Math.abs(dx) / (stage.offsetWidth * 1.6), .5));
    } else {
      var dy = Math.max(0, d.dy);
      panel.style.transform = 'translateY(' + dy + 'px) scale(' + (1 - Math.min(dy / 3000, .06)) + ')';
      bg.style.opacity = String(1 - Math.min(dy / 500, .8));
    }
  }
  function end() {
    if (!d) return;
    var s = d; d = null;
    panel.classList.remove('dragging'); root.style.userSelect = '';
    if (!s.axis || s.axis === 'none') return;
    suppressClick = true; setTimeout(function () { suppressClick = false; }, 60);
    var dt = Math.max(1, Date.now() - s.t0);
    if (s.axis === 'x') {
      var v = Math.abs(s.dx) / dt, th = Math.min(110, stage.offsetWidth * .22);
      if (Math.abs(s.dx) > th || (v > .5 && Math.abs(s.dx) > 30)) go(s.dx < 0 ? 1 : -1); else snapBack();
    } else {
      var vy = s.dy / dt;
      if (s.dy > 110 || (vy > .6 && s.dy > 40)) close(true, s.dy); else snapBack();
    }
  }
  panel.addEventListener('touchstart', function (e) { if (e.touches.length === 1) begin(e.touches[0].clientX, e.touches[0].clientY, e.target, 'touch'); }, { passive: true });
  panel.addEventListener('touchmove', function (e) { if (d && e.touches.length === 1) move(e.touches[0].clientX, e.touches[0].clientY, e); }, { passive: false });
  panel.addEventListener('touchend', end); panel.addEventListener('touchcancel', end);
  panel.addEventListener('mousedown', function (e) {
    if (e.button !== 0 || e.target.closest(NOT_MOUSE) && !e.target.closest('.lb-vis')) return;
    if (e.target.closest('a,button')) return;
    e.preventDefault(); // stops native image drag and text selection start on the grab area
    begin(e.clientX, e.clientY, e.target, 'mouse');
  });
  window.addEventListener('mousemove', function (e) { if (d && d.src === 'mouse') move(e.clientX, e.clientY, e); });
  window.addEventListener('mouseup', function () { if (d && d.src === 'mouse') end(); });
  panel.addEventListener('click', function (e) { if (suppressClick) { e.stopPropagation(); e.preventDefault(); } }, true);
  panel.addEventListener('dragstart', function (e) { e.preventDefault(); });

  /* trackpad horizontal gesture */
  var acc = 0, wheelLock = false, wheelT;
  stage.addEventListener('wheel', function (e) {
    if (Math.abs(e.deltaX) <= Math.abs(e.deltaY) || Math.abs(e.deltaX) < 2) return;
    e.preventDefault();
    if (wheelLock) return;
    acc += e.deltaX;
    clearTimeout(wheelT); wheelT = setTimeout(function () { acc = 0; }, 180);
    if (Math.abs(acc) > 60) {
      go(acc > 0 ? 1 : -1); acc = 0; wheelLock = true;
      setTimeout(function () { wheelLock = false; }, 700);
    }
  }, { passive: false });
})();
