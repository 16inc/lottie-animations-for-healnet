// A clock the recorder winds by hand: requestAnimationFrame, performance.now, Date and CSS animations all follow it.
const { chromium } = require('playwright');
const inject = () => {
  let T = 0, live = true, id = 1, q = new Map(); const t0 = performance.now(), rp = performance.now.bind(performance), rr = window.requestAnimationFrame.bind(window), base = Date.parse('2027-01-01T12:00:00Z');
  const clock = () => live ? rp() - t0 : T;
  performance.now = clock; const D = Date; Date.now = () => base + clock(); window.Date = class extends D { constructor(...a) { a.length ? super(...a) : super(base + clock()); } static now() { return base + clock(); } };
  window.requestAnimationFrame = (f) => { const i = id++; q.set(i, f); return i; }; window.cancelAnimationFrame = (i) => q.delete(i);
  const run = () => { const c = [...q.values()]; q.clear(); for (const f of c) try { f(clock()); } catch (e) { console.error(e); } };
  const pump = () => { if (live) { run(); rr(pump); } }; rr(pump);
  let s = 20270101; Math.random = () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const seen = new WeakMap(); const css = () => { for (const a of document.getAnimations()) { if (!seen.has(a)) { a.pause(); seen.set(a, T - (a.currentTime || 0)); } const end = a.effect.getComputedTiming().endTime, t = T - seen.get(a); if (t >= end) a.finish(); else a.currentTime = t; } };
  window.rig = { freeze() { T = clock(); live = false; css(); }, step(ms) { T += ms; run(); css(); }, get t() { return T; },
    ptr(type, x, y, o = {}) { const el = document.elementFromPoint(x, y) || document.body; const e = new PointerEvent(type, { bubbles: true, cancelable: true, clientX: x, clientY: y, pointerId: 1, pointerType: 'mouse', isPrimary: true, button: type === 'pointermove' ? -1 : 0, buttons: o.buttons || 0 }); Object.defineProperty(e, 'timeStamp', { value: T }); el.dispatchEvent(e); } };
  Object.defineProperty(navigator, 'hardwareConcurrency', { get: () => 16 });
};
exports.open = async (url, { w = 1440, h = 810, dpr = 1, ratio = 0 } = {}) => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-lcd-text', '--font-render-hinting=none', '--mute-audio'] });
  const c = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: dpr }); const p = await c.newPage(); const errs = new Set();
  p.on('pageerror', (e) => console.log('ERR', e.message.slice(0, 200))); p.on('console', (m) => { if (m.type() === 'error' && !errs.has(m.text())) { errs.add(m.text()); console.log('LOG', m.text().slice(0, 200)); } });
  if (ratio) await p.addInitScript((r) => Object.defineProperty(window, "devicePixelRatio", { get: () => r }), ratio); await p.addInitScript(inject); await p.goto(url, { waitUntil: 'load', timeout: 60000 }); return { b, p };
};
