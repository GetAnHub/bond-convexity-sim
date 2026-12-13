(() => {
  'use strict';

  const NS = 'http://www.w3.org/2000/svg';
  const MINUS = '−';
  const FREQ = { 1: 'annual', 2: 'semi-annual', 4: 'quarterly', 12: 'monthly' };

  const presets = window.PRESETS || {};
  const form = document.getElementById('bond-form');
  const presetSel = document.getElementById('preset');
  const errorBox = document.getElementById('form-error');
  const sheet = document.getElementById('sheet');
  const shockInput = document.getElementById('shock');
  const shockOut = document.getElementById('shock-out');
  const entry = document.getElementById('entry');
  const rowsEl = document.getElementById('scenario-rows');
  const charts = {
    price: document.getElementById('chart-price'),
    duration: document.getElementById('chart-duration'),
    convexity: document.getElementById('chart-convexity'),
  };

  const state = { data: null, shock: Number(shockInput.value), hover: null, name: '' };

  /* ---------- formatting ---------- */

  function num(v, d) {
    if (!Number.isFinite(v)) return '—';
    const rounded = Number(v.toFixed(d));
    const s = Math.abs(rounded).toLocaleString('en-GB', { minimumFractionDigits: d, maximumFractionDigits: d });
    return (rounded < 0 ? MINUS : '') + s;
  }
  function signed(v, d) {
    if (!Number.isFinite(v)) return '—';
    const rounded = Number(v.toFixed(d));
    if (rounded === 0) return num(0, d);
    return (rounded > 0 ? '+' : MINUS) + num(Math.abs(rounded), d);
  }
  const bp = (v) => (v === 0 ? '0 bp' : (v > 0 ? '+' : MINUS) + Math.abs(v) + ' bp');
  const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  const longDate = (iso) => {
    const [y, m, d] = iso.split('-').map(Number);
    return `${d} ${MONTHS[m - 1]} ${y}`;
  };

  function el(tag, attrs, parent) {
    const node = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs || {})) node.setAttribute(k, v);
    if (parent) parent.appendChild(node);
    return node;
  }

  function niceStep(span, count) {
    const raw = span / count;
    const mag = 10 ** Math.floor(Math.log10(raw));
    const r = raw / mag;
    return (r >= 7.5 ? 10 : r >= 3.5 ? 5 : r >= 1.5 ? 2 : 1) * mag;
  }
  function ticks(lo, hi, step) {
    const out = [];
    for (let v = Math.ceil(lo / step - 1e-9) * step; v <= hi + step * 1e-9; v += step) out.push(Number(v.toFixed(10)));
    return out;
  }
  const decimalsFor = (step) => Math.max(0, -Math.floor(Math.log10(step) + 1e-9));

  /* ---------- form ---------- */

  function fillForm(p) {
    const f = form.elements;
    f.coupon_rate.value = p.coupon_rate;
    f.frequency.value = String(p.frequency);
    f.maturity.value = p.maturity;
    f.settlement.value = p.settlement;
    f.clean_price.value = p.clean_price;
  }

  function readForm() {
    const f = form.elements;
    return {
      name: state.name,
      coupon_rate: f.coupon_rate.value,
      frequency: f.frequency.value,
      maturity: f.maturity.value,
      settlement: f.settlement.value,
      clean_price: f.clean_price.value,
    };
  }

  function showError(message) {
    errorBox.hidden = !message;
    errorBox.textContent = message || '';
    sheet.dataset.state = message && state.data ? 'stale' : 'ok';
  }

  let timer = null;
  let inflight = null;

  function schedule() {
    clearTimeout(timer);
    timer = setTimeout(analyse, 160);
  }

  async function analyse() {
    if (inflight) inflight.abort();
    const ctrl = new AbortController();
    inflight = ctrl;
    sheet.setAttribute('aria-busy', 'true');
    try {
      const res = await fetch('/api/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(readForm()),
        signal: ctrl.signal,
      });
      const body = await res.json();
      if (!res.ok) throw new Error(body.error || 'This bond could not be analysed.');
      showError(null);
      setData(body);
    } catch (err) {
      if (err.name === 'AbortError') return;
      showError(err instanceof TypeError
        ? 'The local server is not responding. Start it again with python app.py.'
        : err.message);
    } finally {
      if (inflight === ctrl) {
        inflight = null;
        sheet.setAttribute('aria-busy', 'false');
      }
    }
  }

  presetSel.addEventListener('change', () => {
    const p = presets[presetSel.value];
    state.name = p ? presetSel.value : '';
    if (p) fillForm(p);
    analyse();
  });

  form.addEventListener('input', (e) => {
    if (e.target === presetSel) return;
    if (presetSel.value) {
      presetSel.value = '';
      state.name = '';
    }
    schedule();
  });
  form.addEventListener('submit', (e) => e.preventDefault());

  /* ---------- shock ---------- */

  function syncSlider() {
    const min = Number(shockInput.min);
    const max = Number(shockInput.max);
    const p = (state.shock - min) / (max - min);
    const at = (q) => `calc(10px + (100% - 20px) * ${q})`;
    shockInput.value = state.shock;
    shockInput.style.setProperty('--from', at(Math.min(0.5, p)));
    shockInput.style.setProperty('--to', at(Math.max(0.5, p)));
    shockOut.textContent = bp(state.shock);
  }

  function setShock(value, press) {
    const span = state.data ? state.data.span_bp : 300;
    state.shock = Math.max(-span, Math.min(span, Math.round(value / 5) * 5));
    syncSlider();
    if (!state.data) return;
    drawCharts();
    renderEntry(press);
    markScenario();
  }

  shockInput.addEventListener('input', () => setShock(Number(shockInput.value), false));
  shockInput.addEventListener('change', () => setShock(Number(shockInput.value), true));

  /* ---------- data ---------- */

  function pointAt(shock) {
    const curve = state.data.curve;
    let best = curve[0];
    for (const p of curve) if (Math.abs(p.shock_bp - shock) < Math.abs(best.shock_bp - shock)) best = p;
    return best;
  }

  function setData(data) {
    state.data = data;
    shockInput.min = -data.span_bp;
    shockInput.max = data.span_bp;
    shockInput.step = data.step_bp;
    syncSlider();
    renderIdent();
    renderFigures();
    drawCharts();
    renderEntry(false);
    renderTable();
  }

  function renderIdent() {
    const b = state.data.bond;
    document.getElementById('bond-name').textContent = state.name || 'Custom bond';
    document.getElementById('bond-meta').textContent = [
      `${num(b.coupon_rate, 2)}% ${FREQ[b.frequency]} coupon`,
      `matures ${longDate(b.maturity)} (${num(b.years_to_maturity, 1)} yrs)`,
      `settles ${longDate(b.settlement)}`,
      `next coupon ${longDate(b.next_coupon)}`,
      `${b.coupons_left} coupons left`,
    ].join(' · ');
  }

  function renderFigures() {
    const f = state.data.figures;
    const decimals = { yield_pct: 3, clean: 2, accrued: 3, dirty: 3, modified: 2, convexity: 1, dv01: 4 };
    document.querySelectorAll('[data-fig]').forEach((node) => {
      const key = node.dataset.fig;
      node.textContent = num(f[key], decimals[key]);
    });
  }

  function renderEntry(press) {
    const p = pointAt(state.shock);
    entry.classList.remove('pressed');
    if (state.shock === 0) {
      entry.innerHTML = '<p class="entry-empty">Move the yield shock to compare the true price with the duration and convexity estimates.</p>';
      return;
    }
    const gain = p.clean - p.est_duration;
    entry.innerHTML = `
      <div><span>Shock on ${longDate(state.data.bond.settlement)}</span><b class="stamp">${bp(p.shock_bp)}</b><small>yield <em>${num(p.yield, 3)}%</em></small></div>
      <div><span>Clean price</span><b>${num(p.clean, 2)}</b><small><em>${signed(p.change_pct, 2)}%</em></small></div>
      <div class="k-dur"><span>Duration only</span><b>${num(p.est_duration, 2)}</b><small>off by <em>${signed(p.est_duration - p.clean, 2)}</em></small></div>
      <div class="k-cvx"><span>Duration + convexity</span><b>${num(p.est_convexity, 2)}</b><small>off by <em>${signed(p.est_convexity - p.clean, 2)}</em></small></div>
      <div><span>Convexity gain</span><b>${signed(gain, 2)}</b><small>pts of par</small></div>`;
    if (press) {
      void entry.offsetWidth;
      entry.classList.add('pressed');
    }
  }

  function renderTable() {
    rowsEl.innerHTML = '';
    for (const s of state.data.scenarios) {
      const tr = document.createElement('tr');
      tr.tabIndex = 0;
      tr.dataset.shock = s.shock_bp;
      tr.innerHTML = `
        <td>${bp(s.shock_bp)}</td>
        <td>${num(s.yield, 3)}%</td>
        <td>${num(s.clean, 2)}</td>
        <td>${signed(s.change_pct, 2)}%</td>
        <td>${signed(s.change_duration_pct, 2)}%</td>
        <td>${signed(s.change_convexity_pct, 2)}%</td>
        <td class="gain-cell">${signed(s.clean - s.est_duration, 2)}</td>`;
      rowsEl.appendChild(tr);
    }
    markScenario();
  }

  function markScenario() {
    rowsEl.querySelectorAll('tr').forEach((tr) => {
      if (Number(tr.dataset.shock) === state.shock) tr.setAttribute('aria-current', 'true');
      else tr.removeAttribute('aria-current');
    });
  }

  rowsEl.addEventListener('click', (e) => {
    const tr = e.target.closest('tr');
    if (tr) setShock(Number(tr.dataset.shock), true);
  });
  rowsEl.addEventListener('keydown', (e) => {
    if (e.key !== 'Enter' && e.key !== ' ') return;
    const tr = e.target.closest('tr');
    if (!tr) return;
    e.preventDefault();
    setShock(Number(tr.dataset.shock), true);
  });

  /* ---------- charts ---------- */

  const SPECS = {
    price: {
      series: [
        { key: 'clean', cls: 'price', label: 'Clean price' },
        { key: 'est_duration', cls: 'dur', label: 'Duration only' },
        { key: 'est_convexity', cls: 'cvx', label: 'Duration + convexity' },
      ],
      domainFrom: ['clean'],
      zero: false,
      decimals: 2,
      par: true,
      gain: true,
    },
    duration: {
      series: [{ key: 'modified', cls: 'price', label: 'Modified duration', unit: ' yrs' }],
      domainFrom: ['modified'],
      zero: true,
      decimals: 2,
    },
    convexity: {
      series: [{ key: 'convexity', cls: 'price', label: 'Convexity' }],
      domainFrom: ['convexity'],
      zero: true,
      decimals: 1,
    },
  };

  function drawCharts() {
    for (const [name, host] of Object.entries(charts)) drawChart(host, SPECS[name]);
  }

  function drawChart(host, spec) {
    const curve = state.data.curve;
    const W = host.clientWidth;
    const H = host.clientHeight;
    if (!W || !H) return;
    const m = { l: 50, r: 16, t: 14, b: 28 };
    const pw = W - m.l - m.r;
    const ph = H - m.t - m.b;

    const xLo = curve[0].yield;
    const xHi = curve[curve.length - 1].yield;
    const sx = (v) => m.l + ((v - xLo) / (xHi - xLo)) * pw;

    const vals = curve.flatMap((p) => spec.domainFrom.map((k) => p[k]));
    let lo = Math.min(...vals);
    let hi = Math.max(...vals);
    if (spec.zero) lo = 0;
    else {
      const pad = (hi - lo) * 0.06 || 1;
      lo -= pad;
      hi += pad;
    }
    const yStep = niceStep(hi - lo, ph > 260 ? 6 : 4);
    lo = spec.zero ? 0 : Math.floor(lo / yStep) * yStep;
    hi = Math.ceil(hi / yStep) * yStep;
    const sy = (v) => m.t + ph - ((v - lo) / (hi - lo)) * ph;

    host._scale = { m, pw, curve };
    host.textContent = '';
    const svg = el('svg', { width: W, height: H, viewBox: `0 0 ${W} ${H}` }, host);
    const clipId = `clip-${host.id}`;
    el('rect', { x: m.l, y: m.t, width: pw, height: ph }, el('clipPath', { id: clipId }, el('defs', {}, svg)));

    // Grid and y ticks
    const grid = el('g', { class: 'grid' }, svg);
    const yd = decimalsFor(yStep);
    for (const v of ticks(lo, hi, yStep)) {
      const y = sy(v);
      el('line', { x1: m.l, x2: m.l + pw, y1: y, y2: y }, grid);
      el('text', { x: m.l - 8, y: y + 4, 'text-anchor': 'end', class: 'tick' }, svg).textContent = num(v, yd);
    }

    // X axis: yield in %
    const xStep = niceStep(xHi - xLo, pw > 520 ? 8 : 4);
    const xd = decimalsFor(xStep);
    const axis = el('g', { class: 'axis-x' }, svg);
    el('line', { x1: m.l, x2: m.l + pw, y1: m.t + ph, y2: m.t + ph, class: 'base' }, axis);
    for (const v of ticks(xLo, xHi, xStep)) {
      const x = sx(v);
      el('line', { x1: x, x2: x, y1: m.t, y2: m.t + ph }, grid);
      el('text', { x, y: H - 8, 'text-anchor': 'middle', class: 'tick' }, svg).textContent = `${num(v, xd)}%`;
    }

    const base = pointAt(0);
    const shock = pointAt(state.shock);
    const plot = el('g', { 'clip-path': `url(#${clipId})` }, svg);

    // Band between today's yield and the shocked yield
    if (state.shock !== 0) {
      const a = sx(base.yield);
      const b = sx(shock.yield);
      el('rect', { x: Math.min(a, b), y: m.t, width: Math.abs(b - a), height: ph, class: 'move' }, plot);
    }

    if (spec.par && lo < 100 && hi > 100) {
      el('line', { x1: m.l, x2: m.l + pw, y1: sy(100), y2: sy(100), class: 'par' }, svg);
      el('text', { x: m.l + pw - 2, y: sy(100) - 5, 'text-anchor': 'end', class: 'par-label' }, svg).textContent = 'par 100';
    }

    if (spec.gain) {
      const top = curve.map((p) => `${sx(p.yield)},${sy(p.clean)}`);
      const bottom = curve.slice().reverse().map((p) => `${sx(p.yield)},${sy(p.est_duration)}`);
      el('polygon', { points: top.concat(bottom).join(' '), class: 'gain' }, plot);
    }

    // Draw estimates first so the true curve sits on top
    for (const s of spec.series.slice().reverse()) {
      const d = curve.map((p, i) => `${i ? 'L' : 'M'}${sx(p.yield).toFixed(1)},${sy(p[s.key]).toFixed(1)}`).join('');
      el('path', { d, class: `line ${s.cls}` }, plot);
    }

    // Shock line and points
    const main = spec.series[0].key;
    if (state.shock !== 0) {
      const x = sx(shock.yield);
      el('line', { x1: x, x2: x, y1: m.t, y2: m.t + ph, class: 'shock-line' }, svg);
      const right = x < m.l + pw - 70;
      el('text', { x: right ? x + 6 : x - 6, y: m.t + 11, 'text-anchor': right ? 'start' : 'end', class: 'shock-tag' }, svg)
        .textContent = bp(state.shock);
      for (const s of spec.series.slice(1)) {
        const y = sy(shock[s.key]);
        if (y >= m.t && y <= m.t + ph) el('circle', { cx: x, cy: y, r: 4, class: `dot-est ${s.cls}` }, svg);
      }
      el('circle', { cx: x, cy: sy(shock[main]), r: 5.5, class: 'dot-shock' }, svg);
    }

    // Today's point, ringed in stamp red
    const bx = sx(base.yield);
    const by = sy(base[main]);
    el('circle', { cx: bx, cy: by, r: 6, class: 'ring' }, svg);
    // Upper right of the point stays clear: every curve here falls as yield rises.
    el('text', { x: bx + 9, y: by - 9, 'text-anchor': 'start', class: 'now-label' }, svg).textContent = 'today';

    // Hover crosshair, shared by every chart
    if (state.hover !== null && curve[state.hover]) {
      const p = curve[state.hover];
      const x = sx(p.yield);
      el('line', { x1: x, x2: x, y1: m.t, y2: m.t + ph, class: 'hover-line' }, svg);
      el('circle', { cx: x, cy: sy(p[main]), r: 3.5, class: 'hover-dot' }, svg);
      const tip = document.createElement('div');
      tip.className = 'tip';
      tip.innerHTML = `<div class="tip-head"><span>Yield ${num(p.yield, 3)}%</span><b>${bp(p.shock_bp)}</b></div>` +
        spec.series.map((s) => `<div><span>${s.label}</span><b>${num(p[s.key], spec.decimals)}${s.unit || ''}</b></div>`).join('') +
        (spec.gain ? `<div><span>Convexity gain</span><b>${signed(p.clean - p.est_duration, 2)}</b></div>` : '');
      host.appendChild(tip);
      const tw = tip.offsetWidth;
      tip.style.left = `${x + 12 + tw > W ? x - 12 - tw : x + 12}px`;
    }
  }

  function indexFromEvent(host, e) {
    const s = host._scale;
    if (!s) return null;
    const rect = host.getBoundingClientRect();
    const t = (e.clientX - rect.left - s.m.l) / s.pw;
    return Math.max(0, Math.min(s.curve.length - 1, Math.round(t * (s.curve.length - 1))));
  }

  for (const host of Object.values(charts)) {
    let dragging = false;
    host.addEventListener('pointerdown', (e) => {
      if (!state.data) return;
      dragging = true;
      host.setPointerCapture(e.pointerId);
      const i = indexFromEvent(host, e);
      state.hover = i;
      setShock(state.data.curve[i].shock_bp, false);
    });
    host.addEventListener('pointermove', (e) => {
      if (!state.data) return;
      const i = indexFromEvent(host, e);
      if (i === state.hover && !dragging) return;
      state.hover = i;
      if (dragging) setShock(state.data.curve[i].shock_bp, false);
      else drawCharts();
    });
    const end = () => {
      if (dragging) {
        dragging = false;
        renderEntry(true);
      }
    };
    host.addEventListener('pointerup', end);
    host.addEventListener('pointercancel', end);
    host.addEventListener('pointerleave', () => {
      if (dragging || !state.data) return;
      state.hover = null;
      drawCharts();
    });
  }

  let frame = 0;
  new ResizeObserver(() => {
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(() => state.data && drawCharts());
  }).observe(sheet);

  /* ---------- start ---------- */

  syncSlider();
  // The select keeps the file's order; the JSON blob arrives with sorted keys.
  const first = presetSel.options.length > 1 ? presetSel.options[0].value : '';
  if (first) {
    presetSel.value = first;
    state.name = first;
    fillForm(presets[first]);
    analyse();
  } else {
    presetSel.value = '';
    entry.innerHTML = '<p class="entry-empty">Enter a bond on the left to see its price, yield and risk.</p>';
    sheet.setAttribute('aria-busy', 'false');
  }
})();
