// The film's small motion kit: every scene is a pure function of time, so any frame (or part of a frame) can be drawn on its own.
const W = 1920, H = 1080, FPS = 60, A = '../assets/';
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, k) => a + (b - a) * k, seg = (t, a, d) => clamp((t - a) / d);
const E = {
  out: (x, p = 4) => 1 - (1 - clamp(x)) ** p, in: (x, p = 3) => clamp(x) ** p,
  io: (x, p = 3.2) => { x = clamp(x); return x ** p / (x ** p + (1 - x) ** p); },                         // the strongly eased snap
  back: (x, s = 1.5) => { x = clamp(x) - 1; return 1 + (s + 1) * x * x * x + s * x * x; },
  spring: (x) => { x = clamp(x); return x >= 1 ? 1 : 1 - Math.exp(-6.2 * x) * Math.cos(9.2 * x); },
};
const INK = '#241910', PAPER = '#FBF6EE';
const cues = [], CUE = (t, k, g = 1, x = {}) => cues.push({ t, k, g, ...x });
const el = (p, css = '', cls = '', tag = 'div') => { const e = document.createElement(tag); if (cls) e.className = cls; e.style.cssText = css; p && p.append(e); return e; };
const waits = [];                                                                                           // pictures still being decoded for this frame

// a line of type: each word stands in its own mask, laid out by the browser itself, so nothing can ever overlap
class Line {
  constructor(p, text, o = {}) {
    this.o = o = { x: 0, y: 0, size: 150, weight: 600, color: INK, align: 'left', track: -0.035, lh: 1.06, gap: 0.06, font: 'SF', sfx: true, ...o };
    this.e = el(p, `position:absolute;white-space:pre;font:${o.weight} ${o.size}px/${o.lh} ${o.font},Inter Display;letter-spacing:${o.track}em;color:${o.color};${o.css || ''}`);
    this.w = text.split(' ').map((s, i) => { if (i) this.e.append(' '); const m = el(this.e, 'display:inline-block;overflow:hidden;vertical-align:top;padding:.10em .09em .24em .05em;margin:-.10em -.09em -.24em -.05em'), n = el(m, 'display:inline-block;will-change:transform', 'mb'); n.textContent = s; return n; });
    this.place(o.x, o.y);
  }
  place(x, y) { const a = this.o.align; this.e.style.left = x + 'px'; this.e.style.top = y + 'px'; this.e.style.transform = a === 'center' ? 'translateX(-50%)' : a === 'right' ? 'translateX(-100%)' : ''; return this; }
  // words rise one after another, hold, and leave upwards through the same masks
  at(tin, tout = 1e9) { this.tin = tin; this.tout = tout; if (this.o.sfx) this.w.forEach((_, i) => CUE(tin + i * this.o.gap + 0.03, 'word', this.o.g ?? 1)); return this; }
  draw(t) {
    const { gap } = this.o; this.w.forEach((n, i) => {
      const a = E.out(seg(t, this.tin + i * gap, 0.50), 4.4), b = E.in(seg(t, this.tout + i * gap * 0.4, 0.26), 2.6), y = (1 - a) * 128 - b * 128;
      n.style.transform = `translate3d(0,${y.toFixed(3)}%,0)`; n.style.visibility = a <= 0 || b >= 1 ? 'hidden' : 'visible';
    });
  }
}

// a picture of the app held off the wall: its crop, its size and its height above the plaster can all move at once
class Panel {
  constructor(p, src, o = {}) {
    this.o = { iw: 1600, ih: 900, r: 26, z: 60, bg: '#313338', ...o };
    this.sh = el(p, 'position:absolute;left:0;top:0;background:#5b4434;opacity:.62;mix-blend-mode:multiply', 'mb'); this.e = el(p, `position:absolute;left:0;top:0;overflow:hidden;background:${this.o.bg}`, 'mb');
    this.img = src ? this.add(src) : null; this.ims = this.img ? [this.img] : [];
  }
  add(src) { const i = el(this.e, 'position:absolute;left:0;top:0;transform-origin:0 0;will-change:transform', '', 'img'); i.src = src; waits.push(i.decode().catch(() => console.error('missing ' + src))); return i; }
  layer(src, iw = 1600, ih = 900) { const i = this.add(src); i._w = iw; i._h = ih; i.style.opacity = 0; this.ims.push(i); return i; }
  // x y w h on the wall; c = [cx, cy, cw] the part of the picture shown (its height follows)
  set({ x, y, w, h, r = this.o.r, c, z = this.o.z, im = this.img, k = 1, op = 1, rot = 0 }) {
    const e = this.e, s = this.sh, show = op > 0 && w > 0 && h > 0; e.style.display = s.style.display = show ? '' : 'none'; if (!show) return;
    e.style.width = s.style.width = w + 'px'; e.style.height = s.style.height = h + 'px'; e.style.borderRadius = s.style.borderRadius = r + 'px';
    e.style.transform = `translate3d(${x}px,${y}px,0) scale(${k}) rotate(${rot}deg)`; s.style.transform = `translate3d(${x + z * 0.95}px,${y + z * 0.60}px,0) scale(${k}) rotate(${rot}deg)`; s.style.filter = `blur(${1.5 + z * 0.10}px)`; e.style.opacity = op; s.style.opacity = 0.62 * op * clamp(z / 8);
    if (im && c) { const q = w / c[2], iw = im._w || this.o.iw; im.style.width = iw + 'px'; im.style.transform = `translate3d(${-c[0] * q}px,${-c[1] * q}px,0) scale(${q})`; }
  }
}
const lerpBox = (a, b, k) => { const o = { ...b }; for (const n of ['x', 'y', 'w', 'h', 'r', 'z', 'k', 'op', 'rot']) if (a[n] !== undefined && b[n] !== undefined) o[n] = mix(a[n], b[n], k); if (a.c && b.c) o.c = a.c.map((v, i) => mix(v, b.c[i], k)); return o; };

// filmed footage, shown by the frame
class Clip {
  constructor(p, name, n, css = '') { this.name = name; this.n = n; this.e = el(p, 'position:absolute;left:0;top:0;width:100%;height:100%;object-fit:cover;' + css, '', 'img'); this.f = -1; }
  draw(i) { i = clamp(Math.floor(i), 0, this.n - 1); if (i === this.f) return; this.f = i; this.e.src = `${A}clip/${this.name}/${String(i).padStart(4, '0')}.jpg`; waits.push(this.e.decode().catch(() => console.error('clip ' + this.name + i))); }
}
// the moving sunlight on the wall behind the flat scenes
class Wall {
  constructor(p, start = 0, ox = -384, oy = -40, s = 1) { this.s = start; this.e = el(p, `position:absolute;left:0;top:0;width:2304px;height:1296px;transform-origin:50% 50%`, '', 'img'); this.o = [ox, oy, s]; this.f = -1; }
  draw(t, dx = 0, dy = 0, k = 1) { const f = Math.round(this.s + t * FPS) % 640; if (f !== this.f) { this.f = f; this.e.src = `${A}wall/${String(f).padStart(4, '0')}.jpg`; waits.push(this.e.decode().catch(() => 0)); } this.e.style.transform = `translate3d(${this.o[0] + dx}px,${this.o[1] + dy}px,0) scale(${this.o[2] * k})`; }
}
// a camera over a big flat world: held framings joined by snaps
class Cam {
  constructor(root) { this.w = el(root, `position:absolute;left:0;top:0;width:0;height:0;transform-origin:0 0;will-change:transform`); this.keys = []; }
  key(t, x, y, z = 1, d = 0.5, p = 3.4, r = 0) { this.keys.push({ t, x, y, z, d, p, r }); return this; }
  pos(t) { let c = { ...this.keys[0] }; for (const k of this.keys.slice(1)) { if (t < k.t - k.d) break; const e = E.io((t - (k.t - k.d)) / k.d, k.p), z = Math.exp(mix(Math.log(c.z), Math.log(k.z), e)); c = { x: mix(c.x, k.x, e), y: mix(c.y, k.y, e), z, r: mix(c.r, k.r, e) }; } return c; }
  draw(t) { const c = this.pos(t); this.w.style.transform = `translate(${W / 2}px,${H / 2}px) scale(${c.z}) rotate(${c.r}deg) translate(${-c.x}px,${-c.y}px)`; return c; }
}
// four corners -> matrix3d, for laying a flat thing onto a surface seen by the 3D camera
function quad(w, h, q) {
  const [[x0, y0], [x1, y1], [x2, y2], [x3, y3]] = q, dx1 = x1 - x2, dx2 = x3 - x2, dy1 = y1 - y2, dy2 = y3 - y2, sx = x0 - x1 + x2 - x3, sy = y0 - y1 + y2 - y3, d = dx1 * dy2 - dx2 * dy1, g = (sx * dy2 - dx2 * sy) / d, k = (dx1 * sy - sx * dy1) / d;
  const m = [(x1 - x0 + g * x1) / w, (y1 - y0 + g * y1) / w, 0, g / w, (x3 - x0 + k * x3) / h, (y3 - y0 + k * y3) / h, 0, k / h, 0, 0, 1, 0, x0, y0, 0, 1]; return `matrix3d(${m.join(',')})`;
}
const SCENES = {}; const scene = (id, dur, build, o = {}) => (SCENES[id] = { dur, build, w: W, h: H, ...o });
window.boot = async (id) => {
  const s = SCENES[id], root = document.getElementById('stage'); root.style.width = s.w + 'px'; root.style.height = s.h + 'px'; if (s.clear) { root.style.background = 'transparent'; document.documentElement.style.background = document.body.style.background = 'transparent'; }
  await Promise.all([400, 500, 600, 700].map((w) => document.fonts.load(`${w} 40px SF`)).concat([400, 600, 700, 800, 900].map((w) => document.fonts.load(`${w} 40px Nunito`)))); window._draw = await s.build(root); await window.at(0); return { n: Math.round(s.dur * FPS), w: s.w, h: s.h, clear: !!s.clear, cues };
};
window.at = async (t) => { window._draw(t); while (waits.length) await Promise.all(waits.splice(0)); };
// how far anything moves while the shutter is open (half a frame) -> how many slices this frame is made of
window.slices = async (f) => {
  const R = () => [...document.querySelectorAll('.mb')].map((e) => { if (e.style.visibility === 'hidden') return null; const b = e.getBoundingClientRect(); return b.width && b.right > -50 && b.left < W + 50 && b.bottom > -50 && b.top < H + 50 ? [b.left, b.top, b.right, b.bottom] : null; });
  await window.at(f / FPS); const a = R(); await window.at((f + 0.5) / FPS); const b = R(); let d = 0; a.forEach((p, i) => { if (p && b[i]) for (let k = 0; k < 4; k++) d = Math.max(d, Math.abs(p[k] - b[i][k])); }); return d < 2.5 ? 1 : clamp(Math.ceil(d / 2), 5, 22);
};
