/* ==========================================================================
   Formació Claude — motor de càmera
   Un sol "món" DOM i una càmera virtual que viatja entre parades (STOPS).
   → / ← parada següent / anterior · ↑ / ↓ capítol · O mapa · N notes · F pantalla completa
   ========================================================================== */
(function () {
  'use strict';

  const W = 1920, H = 1080;
  const RHO = 1.25;                       // curvatura del vol (més alt = més zoom-out en trànsit)
  const STOPS = window.STOPS || [];
  const N = STOPS.length;
  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
  const stage = $('#stage'), world = $('#world');
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  const ease = t => (t < 0.5 ? 8 * t * t * t * t : 1 - Math.pow(-2 * t + 2, 4) / 2);   // quart in-out: arrencada i frenada suaus, centre ràpid

  const keyIndex = {};
  STOPS.forEach((s, i) => { keyIndex[s.key] = i; });

  /* ---------- escenari 16:9 ---------- */
  function fit() {
    const k = Math.min(window.innerWidth / W, window.innerHeight / H);
    stage.style.transform = 'translate(-50%,-50%) scale(' + k + ')';
  }
  window.addEventListener('resize', fit);
  fit();

  /* ---------- partició de text en paraules ---------- */
  function splitWords(root) {
    let i = 0;
    const unit = node => {
      const w = document.createElement('span'); w.className = 'w';
      const wi = document.createElement('span'); wi.className = 'wi';
      wi.style.setProperty('--i', i++);
      wi.appendChild(node); w.appendChild(wi);
      return w;
    };
    const walk = node => {
      Array.from(node.childNodes).forEach(n => {
        if (n.nodeType === 3) {
          const frag = document.createDocumentFragment();
          n.textContent.split(/(\s+)/).forEach(tok => {
            if (!tok) return;
            if (/^\s+$/.test(tok)) frag.appendChild(document.createTextNode(' '));
            else frag.appendChild(unit(document.createTextNode(tok)));
          });
          node.replaceChild(frag, n);
        } else if (n.nodeType === 1) {
          if (n.tagName === 'BR') return;
          if (n.classList.contains('grad') || n.hasAttribute('data-atom')) {
            const ph = document.createComment('');
            node.replaceChild(ph, n);
            node.replaceChild(unit(n), ph);
          } else walk(n);
        }
      });
    };
    walk(root);
  }
  $$('[data-split]').forEach(splitWords);

  /* ---------- actors: què és visible a cada parada ---------- */
  const actors = $$('[data-in],[data-at]').map(el => {
    const ranges = [];
    if (el.dataset.at) {
      el.dataset.at.trim().split(/\s+/).forEach(tok => {
        const m = tok.split('..');
        const a = keyIndex[m[0]], b = keyIndex[m[1] || m[0]];
        if (a == null || b == null) { console.warn('[deck] parada desconeguda:', tok, el); return; }
        ranges.push([a, b]);
      });
    } else {
      const a = keyIndex[el.dataset.in];
      const b = el.dataset.out ? keyIndex[el.dataset.out] - 1 : N - 1;
      if (a == null || isNaN(b)) console.warn('[deck] parada desconeguda:', el.dataset.in, el.dataset.out, el);
      else ranges.push([a, b]);
    }
    return { el, ranges, on: null };
  });

  /* ---------- estat acumulat (data-* i variables CSS) ---------- */
  const initial = {};
  STOPS.forEach(s => {
    if (!s.set) return;
    Object.keys(s.set).forEach(sel => {
      const el = $(sel);
      if (!el) { console.warn('[deck] set: no trobo', sel); return; }
      initial[sel] = initial[sel] || {};
      Object.keys(s.set[sel]).forEach(k => {
        if (k in initial[sel]) return;
        initial[sel][k] = k.startsWith('--') ? el.style.getPropertyValue(k) : (el.dataset[k] == null ? '' : el.dataset[k]);
      });
    });
  });
  const cum = [];
  (function () {
    const acc = {};
    Object.keys(initial).forEach(sel => { acc[sel] = Object.assign({}, initial[sel]); });
    STOPS.forEach((s, i) => {
      if (s.set) Object.keys(s.set).forEach(sel => { if (acc[sel]) Object.assign(acc[sel], s.set[sel]); });
      cum[i] = JSON.parse(JSON.stringify(acc));
    });
  })();
  function applyState(i) {
    const st = cum[i];
    Object.keys(st).forEach(sel => {
      const el = $(sel); if (!el) return;
      Object.keys(st[sel]).forEach(k => {
        const v = String(st[sel][k]);
        if (k.startsWith('--')) { if (el.style.getPropertyValue(k) !== v) el.style.setProperty(k, v); }
        else if (el.dataset[k] !== v) el.dataset[k] = v;
      });
    });
  }

  /* ---------- geometria ---------- */
  function wrect(el) {
    let x = 0, y = 0, n = el;
    while (n && n !== world) { x += n.offsetLeft; y += n.offsetTop; n = n.offsetParent; }
    return { x, y, w: el.offsetWidth, h: el.offsetHeight };
  }
  function viewOf(c, prev) {
    if (!c) return prev;
    if (typeof c === 'string') c = { el: c };
    if (c.el) {
      const el = $(c.el);
      if (!el) { console.warn('[deck] cam: no trobo', c.el); return prev; }
      const r = wrect(el);
      const w = c.w || Math.max(r.w, r.h * W / H) * (1 + 2 * (c.pad || 0));
      const h = w * H / W;
      let x = r.x + r.w * (c.rx == null ? 0.5 : c.rx);
      let y = r.y + r.h * (c.ry == null ? 0.5 : c.ry);
      if (c.shift) { x -= c.shift[0] * w; y -= c.shift[1] * h; }
      return { x, y, w };
    }
    return { x: c.x, y: c.y, w: c.w };
  }
  let views = [];
  function computeViews() {
    let prev = { x: W / 2, y: H / 2, w: W };
    views = STOPS.map(s => (prev = viewOf(s.cam, prev)));
  }

  /* ---------- càmera ---------- */
  const zoomEls = $$('[data-wmin],[data-wmax]').map(el => ({
    el, min: +el.dataset.wmin || 0, max: +el.dataset.wmax || 0, k: +el.dataset.wk || 1, last: -1
  }));
  let depthEls = [];
  function measureDepth() {
    depthEls = $$('[data-depth]').map(el => {
      const r = wrect(el);
      return { el, d: parseFloat(el.dataset.depth), cx: r.x + r.w / 2, cy: r.y + r.h / 2 };
    });
  }

  let cur = { x: W / 2, y: H / 2, w: W };
  function setCam(v) {
    cur = v;
    const s = W / v.w;
    world.style.transform = 'translate(' + (W / 2 - v.x * s).toFixed(2) + 'px,' + (H / 2 - v.y * s).toFixed(2) + 'px) scale(' + s.toFixed(5) + ')';
    for (let i = 0; i < zoomEls.length; i++) {
      const z = zoomEls[i];
      let o = 1;
      if (z.min) o *= smooth(z.min * 0.55, z.min, v.w);
      if (z.max) o *= 1 - smooth(z.max, z.max * 1.7, v.w);
      o *= z.k;
      if (Math.abs(o - z.last) > 0.003) {
        z.el.style.opacity = o.toFixed(3);
        z.el.style.visibility = o < 0.004 ? 'hidden' : 'visible';
        z.last = o;
      }
    }
    for (let i = 0; i < depthEls.length; i++) {
      const p = depthEls[i];
      p.el.style.translate = ((v.x - p.cx) * p.d).toFixed(1) + 'px ' + ((v.y - p.cy) * p.d).toFixed(1) + 'px';
    }
    if (window.BG) window.BG.cam(v.x, v.y, v.w);
  }

  // Interpolació de zoom suau (van Wijk & Nuij): pan i zoom com un sol moviment de càmera.
  function interpZoom(p0, p1, rho) {
    const ux0 = p0[0], uy0 = p0[1], w0 = p0[2], ux1 = p1[0], uy1 = p1[1], w1 = p1[2];
    const dx = ux1 - ux0, dy = uy1 - uy0, d2 = dx * dx + dy * dy;
    const rho2 = rho * rho, rho4 = rho2 * rho2;
    let fn, S;
    if (d2 < 1e-9) {
      S = Math.log(w1 / w0) / rho;
      fn = t => [ux0 + t * dx, uy0 + t * dy, w0 * Math.exp(rho * t * S)];
    } else {
      const d1 = Math.sqrt(d2);
      const b0 = (w1 * w1 - w0 * w0 + rho4 * d2) / (2 * w0 * rho2 * d1);
      const b1 = (w1 * w1 - w0 * w0 - rho4 * d2) / (2 * w1 * rho2 * d1);
      const r0 = Math.log(Math.sqrt(b0 * b0 + 1) - b0);
      const r1 = Math.log(Math.sqrt(b1 * b1 + 1) - b1);
      S = (r1 - r0) / rho;
      fn = t => {
        const s = t * S, c0 = Math.cosh(r0);
        const u = (w0 / (rho2 * d1)) * (c0 * Math.tanh(rho * s + r0) - Math.sinh(r0));
        return [ux0 + u * dx, uy0 + u * dy, (w0 * c0) / Math.cosh(rho * s + r0)];
      };
    }
    fn.len = Math.abs(S) * rho;
    return fn;
  }

  let anim = null;
  function travel(target, forced) {
    const it = interpZoom([cur.x, cur.y, cur.w], [target.x, target.y, target.w], RHO);
    const dur = forced || clamp(560 + it.len * 400, 860, 2150);
    const token = {};
    anim = token;
    const t0 = performance.now();
    // el món viatja com a textura (classe «cruise»); si el zoom la supera un 22 %, es repinta nítida a l'escala nova
    let raster = 1920 / cur.w, hold = false;
    stage.classList.add('moving', 'cruise');
    const finish = () => {
      if (anim !== token) return;
      anim = null;
      setCam(target);
      stage.classList.remove('moving', 'cruise');
    };
    const frame = now => {
      if (anim !== token) return;
      const t = clamp((now - t0) / dur, 0, 1);
      const p = it(ease(t));
      setCam({ x: p[0], y: p[1], w: p[2] });
      const sc = 1920 / p[2];
      if (hold) { stage.classList.add('cruise'); hold = false; raster = sc; }
      else if (sc > raster * 1.22) { stage.classList.remove('cruise'); hold = true; }
      if (t < 1) requestAnimationFrame(frame); else finish();
    };
    requestAnimationFrame(frame);
    setTimeout(finish, dur + 180);        // xarxa de seguretat si la pestanya queda en segon pla
    return dur;
  }

  /* ---------- HUD ---------- */
  const chapters = [];
  STOPS.forEach((s, i) => {
    const last = chapters[chapters.length - 1];
    if (!last || last.name !== s.ch) chapters.push({ name: s.ch, from: i, to: i });
    else last.to = i;
  });
  const hudBar = $('#hud-bar'), hudCh = $('#hud-ch'), hudCount = $('#hud-count'), notesEl = $('#notes');
  chapters.forEach(c => {
    const seg = document.createElement('div');
    seg.className = 'seg';
    seg.style.flex = String(c.to - c.from + 1);
    seg.appendChild(document.createElement('i'));
    hudBar.appendChild(seg);
    c.seg = seg;
  });
  const pad2 = n => (n < 10 ? '0' : '') + n;
  function updateHud(i) {
    const s = STOPS[i];
    let ci = 0;
    chapters.forEach((c, k) => {
      const f = i > c.to ? 1 : i < c.from ? 0 : (i - c.from + 1) / (c.to - c.from + 1);
      c.seg.firstChild.style.width = (f * 100).toFixed(1) + '%';
      const isCur = i >= c.from && i <= c.to;
      c.seg.classList.toggle('cur', isCur);
      if (isCur) ci = k;
    });
    hudCh.innerHTML = '<b>' + pad2(ci + 1) + '</b>' + s.ch;
    hudCount.textContent = pad2(i + 1) + ' / ' + pad2(N);
    notesEl.innerHTML = '<b>' + s.key + '</b>' + (s.notes || '—');
  }

  /* ---------- navegació ---------- */
  let index = -1, overview = false;
  function apply(i) {
    const s = STOPS[i];
    actors.forEach(a => {
      const on = a.ranges.some(r => i >= r[0] && i <= r[1]);
      if (on !== a.on) { a.el.classList.toggle('on', on); a.on = on; }
    });
    applyState(i);
    stage.dataset.stop = s.key;
    stage.dataset.theme = s.theme || 'dark';
    if (window.BG) window.BG.amount(s.glow == null ? 1 : s.glow);
    updateHud(i);
    try { history.replaceState(null, '', '#/' + s.key); /* «#/clau»: mai coincideix amb un id del DOM */ } catch (e) { /* file:// */ }
  }

  function go(i, o) {
    o = o || {};
    i = clamp(i, 0, N - 1);
    if (overview) { overview = false; stage.classList.remove('overview'); o.force = true; }
    if (i === index && !o.force) return;
    const prev = index;
    index = i;
    const s = STOPS[i], target = views[i];
    const fwd = prev < 0 || i >= prev;
    const same = Math.abs(cur.x - target.x) < 0.5 && Math.abs(cur.y - target.y) < 0.5 && Math.abs(cur.w - target.w) < 0.5;
    let dur = 0;
    if (o.instant) { anim = null; stage.classList.remove('moving', 'cruise'); setCam(target); }
    else if (!same) dur = travel(target, s.dur);
    const arrive = fwd && !o.instant ? Math.round(dur * (s.lead == null ? 0.52 : s.lead)) : 0;
    stage.style.setProperty('--arrive', arrive + 'ms');
    stage.dataset.dir = fwd ? 'fwd' : 'back';
    apply(i);
  }
  const next = () => go(index + 1);
  const prev = () => go(index - 1);
  function chapter(dir) {
    const ci = chapters.findIndex(c => index >= c.from && index <= c.to);
    if (dir > 0) go(chapters[Math.min(ci + 1, chapters.length - 1)].from);
    else go(index > chapters[ci].from ? chapters[ci].from : chapters[Math.max(ci - 1, 0)].from);
  }
  function toggleOverview() {
    overview = !overview;
    stage.classList.toggle('overview', overview);
    if (overview && window.OVERVIEW) travel(window.OVERVIEW, 1700);
    else { overview = false; go(index, { force: true }); }
  }
  function toggleFS() {
    if (document.fullscreenElement) document.exitFullscreen();
    else document.documentElement.requestFullscreen && document.documentElement.requestFullscreen();
  }

  window.addEventListener('keydown', e => {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    let used = true;
    switch (e.key) {
      case 'ArrowRight': case 'PageDown': case ' ': case 'Enter': next(); break;
      case 'ArrowLeft': case 'PageUp': case 'Backspace': prev(); break;
      case 'ArrowDown': chapter(1); break;
      case 'ArrowUp': chapter(-1); break;
      case 'Home': go(0); break;
      case 'End': go(N - 1); break;
      case 'o': case 'O': case 'm': case 'M': toggleOverview(); break;
      case 'f': case 'F': toggleFS(); break;
      case 'n': case 'N': stage.classList.toggle('notes'); break;
      case 'h': case 'H': stage.classList.toggle('nohud'); break;
      case '?': stage.classList.toggle('help'); break;
      case 'Escape': if (overview) toggleOverview(); stage.classList.remove('help'); break;
      default: used = false;
    }
    if (used) e.preventDefault();
  });

  // cursor discret
  let idleT = null;
  const wake = () => {
    document.body.classList.remove('idle');
    clearTimeout(idleT);
    idleT = setTimeout(() => document.body.classList.add('idle'), 2200);
  };
  window.addEventListener('mousemove', wake);
  wake();

  /* ---------- arrencada ---------- */
  function start() {
    computeViews();
    measureDepth();
    const h = decodeURIComponent((location.hash || '').replace(/^#\/?/, ''));
    go(keyIndex[h] != null ? keyIndex[h] : 0, { instant: true, force: true });
    requestAnimationFrame(() => document.body.classList.remove('loading'));
  }
  const fontsReady = document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve();
  Promise.race([fontsReady, new Promise(r => setTimeout(r, 1200))]).then(start);

  window.DECK = {
    go, next, prev, chapter, toggleOverview,
    get index() { return index; },
    get cam() { return cur; },
    get views() { return views; },
    stops: STOPS, keyIndex, wrect,
    recompute() { computeViews(); measureDepth(); go(index, { instant: true, force: true }); }
  };
})();
