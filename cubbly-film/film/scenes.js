const CAP = A + 'cap/', CUB = (n) => A + `demo/cub-${n}.svg`, MARK = (n) => A + `demo/marks/${n}.png`, COVER = (n) => A + `demo/covers/${n}.png`, ICON = (n) => A + `app/icons/${n}.svg`;
const BROWN = '#906f5e', DARK = '#313338', DEEP = '#1e1f22';
const pic = (p, src, css = '', cls = '') => { const i = el(p, 'position:absolute;' + css, cls, 'img'); i.src = src; waits.push(i.decode().catch(() => console.error('missing ' + src))); return i; };
const box = (e, x, y, w, h, r) => { e.style.left = x + 'px'; e.style.top = y + 'px'; e.style.width = w + 'px'; e.style.height = h + 'px'; if (r !== undefined) e.style.borderRadius = r + 'px'; };

// ── A: the display on the desk. The brand colour is the whole screen, then folds into the app's own Home button ─────────────────────
scene('A_d', 6.95, (root) => {
  const k = 1.2, app = el(root, 'position:absolute;inset:0;background:' + DARK); const cut = [[0, 84], [84, 264], [348, 1014], [1362, 238]].map(([x, w], i) => { const d = el(app, `position:absolute;left:${x * k}px;top:0;width:${w * k + 1}px;height:1080px;overflow:hidden;background:${i === 0 ? '#1e1f22' : i === 1 ? '#2b2d31' : DARK}`); return pic(d, CAP + 'server.png', `left:${-x * k}px;top:0;width:1920px`); });
  const b = el(root, `position:absolute;background:${BROWN};overflow:hidden`), bear = pic(root, A + 'app/cubbly-bear.png', 'width:420px;transform-origin:50% 50%'); CUE(4.62, 'morph'); [0, 1, 2, 3].forEach((i) => CUE(4.80 + i * 0.06, 'tick', 0.5));
  return (t) => {
    const e = E.io(seg(t, 4.50, 0.62), 3.4), x = mix(0, 14 * k, e), y = mix(0, 78 * k, e), w = mix(1920, 56 * k, e), h = mix(1080, 56 * k, e); box(b, x, y, w, h, mix(0, 28 * k, Math.min(1, e * 1.15))); b.style.opacity = t > 5.13 ? 0 : 1;
    const bw = mix(430, 39 * k, e), peek = E.spring(seg(t, 3.35, 0.9)); bear.style.width = bw + 'px'; bear.style.left = x + w / 2 - bw / 2 + 'px'; bear.style.top = y + h / 2 - bw * 0.44 + mix(-760 * (1 - peek), 0, e) * (e < 1 ? 1 : 0) + 'px'; bear.style.opacity = t > 5.13 ? 0 : 1;
    cut.forEach((i, n) => { const a = E.out(seg(t, 4.72 + n * 0.06, 0.55), 4.2); i.style.transform = `translateY(${(1 - a) * 90}px)`; i.style.opacity = clamp(a * 1.6); });
  };
});
const wallLine = (id, text, dur, tin, tout, w, h, size, o = {}) => scene(id, dur, (root) => { const L = text.split('|').map((s, i, a) => new Line(root, s, { x: w / 2, y: h / 2 - (a.length * size * 1.08) / 2 + i * size * 1.08, size, align: 'center', ...o }).at(tin + i * 0.16, tout + i * 0.05)); return (t) => L.forEach((l) => l.draw(t)); }, { w, h, clear: true });
wallLine('A_w1', 'A cozy corner', 2.4, 0.25, 1.42, 1980, 420, 250);
wallLine('A_w2', 'of the internet.', 3.6, 1.86, 3.02, 1980, 420, 250);
wallLine('A_w3', 'Meet Cubbly.', 6.95, 3.98, 99, 1920, 400, 250);

// ── F: one window on the sunlit wall that keeps becoming the next thing ───────────────────────────────────────────────────────────
scene('F', 7.55, (root) => { CUE(4.36, 'lock');
  const wall = new Wall(root, 60), p = new Panel(root, CAP + 'server.png'), im = { s: p.img, g: p.layer(CAP + 'group.png'), d: p.layer(CAP + 'dm.png'), e: p.layer(CAP + 'pick-3.png'), a: p.layer(CAP + 'pick-4.png') };
  const lock = el(p.e, 'position:absolute;inset:0;display:flex;align-items:center;justify-content:center;gap:34px;background:#1e1f22;opacity:0;font:800 58px Nunito;color:#f2f3f5;white-space:nowrap'); lock.innerHTML = `<svg width="66" height="74" viewBox="0 0 22 25" fill="none"><path id="sh" d="M5.500 11V7.500a5.500 5.500 0 0 1 11 0V11" stroke="#3ba55c" stroke-width="2.800" stroke-linecap="round"/><rect x="2" y="10.500" width="18" height="13" rx="4" fill="#3ba55c"/></svg><span>End-to-end encrypted</span>`; const sh = lock.querySelector('#sh');
  const full = { x: 0, y: 0, w: 1920, h: 1080, r: 0, z: 0, c: [0, 0, 1600] };
  const B = [
    { t: 0.22, d: 0.62, im: 's', word: 'Servers.', b: { x: 1000, y: 110, w: 760, h: 860, r: 34, z: 74, c: [0, 62, 348] } },
    { t: 1.18, im: 's', word: 'Channels.', b: { x: 1090, y: 90, w: 600, h: 900, r: 34, z: 74, c: [84, 111, 264] } },
    { t: 2.08, im: 'g', word: 'Group|chats.', b: { x: 1130, y: 110, w: 510, h: 860, r: 38, z: 74, c: [1361, 64, 238] } },
    { t: 2.98, im: 'd', word: 'DMs.', b: { x: 850, y: 244, w: 930, h: 592, r: 40, z: 74, c: [358, 284, 470] } },
    { t: 3.88, im: 'l', word: 'Private|rooms.', b: { x: 1010, y: 446, w: 800, h: 176, r: 88, z: 56 } },
    { t: 4.82, im: 'e', word: 'Stickers. GIFs.|Every emoji.', size: 124, b: { x: 1130, y: 110, w: 650, h: 830, r: 36, z: 74, c: [886, 366, 402] } },
    { t: 5.86, im: 'a', word: 'Games in|every chat.', size: 150, b: { x: 1060, y: 160, w: 700, h: 760, r: 44, z: 74, c: [999, 488, 320] } },
  ]; const OUT = 7.02;
  B.forEach((q, i) => { const nx = B[i + 1]?.t ?? OUT - 0.10, S = q.size || 172, rows = q.word.split('|'); q.L = rows.map((s, k) => new Line(root, s, { x: 130, y: 540 - rows.length * S * 0.53 + k * S * 1.05, size: S }).at(q.t + (i ? 0.20 : 0.44) + k * 0.12, nx - 0.10 + k * 0.03)); CUE(q.t + 0.04, i ? 'morph' : 'lift', 0.9); }); CUE(OUT, 'whoosh', 1);
  return (t) => {
    let cur = full, src = 's', prev = 's', mixk = 1; wall.draw(t); for (const q of B) { if (t < q.t) break; const e = E.io(seg(t, q.t, q.d || 0.46), 3.3); cur = lerpBox(cur, { c: cur.c, ...q.b }, e); prev = src; src = q.im; mixk = seg(t, q.t + 0.13, 0.13); }
    const z = E.io(seg(t, OUT, 0.52), 3.4); if (z > 0) { cur = lerpBox(cur, { x: -20, y: -20, w: 1960, h: 1120, r: 0, z: 0, c: cur.c }, z); }
    p.set({ ...cur, im: null }); const h = cur.w / (cur.c ? cur.c[2] : 1600);
    for (const n in im) { const i = im[n]; i.style.opacity = (n === src ? (prev === src ? 1 : mixk) : n === prev && mixk < 1 ? 1 : 0) * (1 - seg(t, OUT, 0.2)); i.style.zIndex = n === src ? 2 : 1; i.style.width = '1600px'; i.style.transform = `translate3d(${-cur.c[0] * h}px,${-cur.c[1] * h}px,0) scale(${h})`; }
    lock.style.zIndex = 3; lock.style.opacity = src === 'l' ? mixk : prev === 'l' ? 1 - mixk : 0; const cl = E.back(seg(t, 4.30, 0.34), 2.4); sh.setAttribute('transform', `translate(0 ${-2.6 * (1 - cl)})`); B.forEach((q) => q.L.forEach((l) => l.draw(t)));
  };
});

// ── V: a call. Tiles, a stream that opens out of one of them, faces, and the three quiet promises ───────────────────────────────────
scene('V', 7.6, (root) => {
  root.style.background = DARK; const bg = el(root, `position:absolute;inset:0;background:${DARK}`), PP = [[2, '#ee8078'], [9, '#1f1f6e'], [10, '#8fc0f5'], [7, '#4a6bf0'], [8, '#f7d560'], [11, '#3cb09a'], [12, '#a78bea'], [5, '#f39c4a']];
  const g = (i) => ({ x: 84 + (i % 4) * 444, y: 372 + Math.floor(i / 4) * 292, w: 420, h: 268, r: 24 }), side = (i) => ({ x: 1500, y: 84 + i * 262, w: 336, h: 238, r: 24 }), vid = (i) => ({ x: 812 + (i % 2) * 524, y: 122 + Math.floor(i / 2) * 430, w: 500, h: 406, r: 34 });
  const T = PP.map(([n, c], i) => { const e = el(bg, `position:absolute;overflow:hidden;background:${DEEP}`, 'mb'), tint = el(e, `position:absolute;inset:0;background:${c}`), a = pic(e, CUB(n), 'left:50%;top:50%'), ring = el(e, 'position:absolute;inset:0;border:6px solid #3ba55c'); return { e, a, ring, tint, n, c }; });
  const talk = [[1, 0.55, 1.0], [4, 0.95, 1.5], [3, 1.3, 9], [6, 1.45, 1.9]], stream = new Clip(T[3].e, 'cat', 130), live = el(T[3].e, 'position:absolute;right:26px;top:26px;padding:7px 18px;border-radius:12px;background:#ed4245;color:#fff;font:900 26px Nunito;letter-spacing:.02em'); live.textContent = 'LIVE';
  const waves = el(root, 'position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none'), arcs = [-1, 1].flatMap((d) => [0, 1, 2].map((i) => ({ d, i, e: el(waves, `position:absolute;border:7px solid #fff;border-radius:50%;width:${70 + i * 64}px;height:${70 + i * 64}px;clip-path:inset(18% ${d > 0 ? '0 18% 72%' : '72% 18% 0'})`) })));
  const L = [new Line(root, 'Voice calls.', { x: 84, y: 130, size: 160, color: '#fff' }).at(0.10, 1.66), new Line(root, 'Screen share,', { x: 84, y: 896, size: 122, color: '#fff' }).at(2.05, 3.42), new Line(root, 'in stereo.', { x: 868, y: 896, size: 122, color: '#a7adb8' }).at(2.50, 3.44), new Line(root, 'Video', { x: 84, y: 360, size: 184, color: '#fff' }).at(3.78, 4.72), new Line(root, 'calls.', { x: 84, y: 545, size: 184, color: '#fff' }).at(3.88, 4.75)];
  [0, 1, 2, 3, 4, 5, 6, 7].forEach((i) => CUE(0.16 + i * 0.05, 'pop', 0.7)); CUE(0.1, 'app:join-call', 0.8); CUE(1.78, 'morph'); CUE(1.98, 'app:screenshare-start', 0.8); CUE(3.52, 'morph'); CUE(3.62, 'app:camera-on', 0.7); CUE(4.80, 'whoosh', 0.7);
  // the facts, each on its own card
  const F = [['Reconnects|by itself.', 4.92], ['Servers|near you.', 5.68], ['Hides|your IP.', 6.44]], END = 7.16; const c1 = new Panel(root, CAP + 'call.png', { bg: DEEP }), c2 = new Panel(root, null, { bg: DEEP }), c3 = el(root, `position:absolute;background:${DEEP};overflow:hidden;font:800 50px Nunito;color:#f2f3f5`, 'mb');
  c3.innerHTML = '<span style="position:absolute;left:56px;top:50%;transform:translateY(-50%);white-space:nowrap">Hide my IP address in calls</span>'; const tg = el(c3, 'position:absolute;right:52px;top:50%;width:150px;height:84px;margin-top:-42px;border-radius:42px;background:#4e5058'), kn = el(tg, 'position:absolute;top:9px;width:66px;height:66px;border-radius:50%;background:#fff'); [c1, c2].forEach((p) => (p.sh.style.background = '#000')); c2.e.style.font = '800 50px Nunito'; c2.e.innerHTML = '<svg style="position:absolute;left:56px;top:50%;margin-top:-34px" width="68" height="68" viewBox="0 0 24 24" fill="none" stroke="#b5bac1" stroke-width="1.7"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 2.6 3 15.400 0 18M12 3c-3 2.600-3 15.400 0 18"/></svg><span style="position:absolute;left:156px;top:50%;transform:translateY(-50%);color:#f2f3f5;white-space:nowrap">Nearest to you</span><span id="ms" style="position:absolute;right:56px;top:50%;transform:translateY(-50%);color:#3ba55c;white-space:nowrap"></span>'; const ms = c2.e.querySelector('#ms');
  F.forEach(([s, a], i) => { const nx = F[i + 1]?.[1] ?? END + 0.02; s.split('|').forEach((r, k) => L.push(new Line(root, r, { x: 84, y: 372 + k * 148, size: 140, color: '#fff' }).at(a + 0.05 + k * 0.10, nx - (i === F.length - 1 ? 0.10 : 0.26) + k * 0.02))); CUE(a, 'slide', 0.8); }); CUE(6.86, 'toggle'); CUE(END + 0.02, 'whoosh', 1);
  const iris = el(root, 'position:absolute;inset:0;overflow:hidden'), wall = new Wall(iris, 0);
  return (t) => {
    const s1 = E.io(seg(t, 1.72, 0.52), 3.3), s2 = E.io(seg(t, 3.46, 0.52), 3.3), gone = E.in(seg(t, 4.72, 0.30), 2.4);
    T.forEach((q, i) => {
      const pop = E.back(seg(t, 0.10 + i * 0.05, 0.46), 0.9); let b = { ...g(i), op: 1 }; const st = i === 3 ? { x: 84, y: 84, w: 1392, h: 783, r: 34 } : [1, 4, 6].includes(i) ? side([1, 4, 6].indexOf(i)) : { ...g(i), x: g(i).x + (i % 4 < 2 ? -1900 : 1900), y: g(i).y + 500 }; b = lerpBox(b, st, s1);
      const vi = [3, 1, 4, 6].indexOf(i), v = vi >= 0 ? vid(vi) : st; b = lerpBox(b, v, s2); b.y += gone * -1250; box(q.e, b.x, b.y, b.w, b.h, b.r); q.e.style.transform = `scale(${t < 1.7 ? clamp(pop, 0, 2) : 1})`; q.e.style.zIndex = i === 3 ? 3 : 1;
      const f = vi >= 0 ? s2 : 0, sz = mix(Math.min(168, b.h * 0.63), b.h * 1.32, f); q.a.style.width = sz + 'px'; q.a.style.transform = `translate(-50%,-50%) translateY(${f * (b.h * 0.10 + 7 * Math.sin(t * 5 + i * 2))}px) rotate(${f * 2.2 * Math.sin(t * 3.4 + i * 1.7)}deg)`; q.tint.style.opacity = f;
      const on = talk.some(([n, a, z]) => n === i && t > a && t < z) && t < 3.5 ? 1 : (t > 3.95 && t < 4.7 && i === (t < 4.35 ? 1 : 4)) ? 1 : 0; q.ring.style.opacity = on; q.ring.style.borderRadius = b.r + 'px'; q.a.style.boxShadow = on && f < 0.1 ? '0 0 0 7px #3ba55c' : 'none'; q.a.style.borderRadius = '50%';
    });
    const so = seg(t, 1.86, 0.2) * (1 - seg(t, 3.50, 0.18)); stream.e.style.opacity = so; live.style.opacity = so; stream.draw((t - 1.8) * 60);
    arcs.forEach(({ d, i, e }) => { const a = seg(t, 2.62 + i * 0.07, 0.22) * (1 - seg(t, 3.34, 0.14)), r = 35 + i * 32; e.style.opacity = a * (0.95 - i * 0.22) * (0.75 + 0.25 * Math.sin(t * 16 - i * 1.4)); e.style.left = (d > 0 ? 1556 : 1456) - r + (d * (1 - E.out(seg(t, 2.62 + i * 0.07, 0.3))) * -30) + 'px'; e.style.top = 966 - r + 'px'; });
    L.forEach((l) => l.draw(t)); const card = (a, b, B) => { const i = E.out(seg(t, a, 0.46), 4), o = E.in(seg(t, b, 0.24), 2.4); return { ...B, y: B.y + (1 - i) * 900 - o * 1000, op: t < a || o >= 1 ? 0 : 1 }; };
    c1.set({ ...card(4.90, 5.60, { x: 900, y: 368, w: 930, h: 336, r: 44, z: 26 }), c: [90, 743, 254] }); c2.set(card(5.66, 6.36, { x: 900, y: 444, w: 930, h: 190, r: 48, z: 26 })); ms.textContent = Math.round(mix(148, 24, E.out(seg(t, 5.76, 0.5), 3))) + ' ms';
    const c = card(6.42, 99, { x: 900, y: 444, w: 930, h: 190 }); c3.style.display = c.op ? '' : 'none'; box(c3, c.x, c.y, c.w, c.h, 48); const o = E.io(seg(t, 6.82, 0.26), 2.6); tg.style.background = `color-mix(in srgb, #4e5058 ${100 - o * 100}%, #43b581)`; kn.style.left = mix(9, 75, o) + 'px';
    // the switch's own white dot opens onto the wall
    const z = E.in(seg(t, END, 0.40), 2.7), R = mix(33, 2150, z), cx = 1830 - 52 - 150 + 75 + 33, cy = 539; iris.style.display = t < END ? 'none' : ''; iris.style.clipPath = `circle(${R}px at ${cx}px ${cy}px)`; iris.style.background = '#fff'; wall.e.style.opacity = seg(t, END + 0.06, 0.22); wall.draw(t - END);
  };
});

// ── N: new today, and the first bot walks into its frame ────────────────────────────────────────────────────────────────────────────
const PRINT0 = [[368.7, 60.6], [1572.7, 27.7], [1579.1, 801.4], [362.9, 792.3]];
scene('N', 2.35, (root) => {
  const wall = new Wall(root, 26), a = new Line(root, 'Say hello to', { x: 960, y: 392, size: 260, align: 'center' }).at(0.02, 0.84), b = new Line(root, 'Bots.', { x: 846, y: 412, size: 230, align: 'right' }).at(1.10, 1.50);
  const sh = el(root, 'position:absolute;left:0;top:0;width:734px;height:454px;transform-origin:0 0;background:#5b4434;mix-blend-mode:multiply;opacity:.6;filter:blur(3px)'), f = el(root, 'position:absolute;left:0;top:0;width:734px;height:454px;transform-origin:0 0;background:#f6f1e8;overflow:hidden', 'mb'), art = pic(f, COVER('warden'), 'object-fit:cover'), mk = pic(f, MARK('warden'), 'object-fit:cover'), wood = el(f, 'position:absolute;inset:0;border:17px solid #7a4a28'); CUE(1.20, 'pop', 1); CUE(1.62, 'morph', 1);
  return (t) => {
    wall.draw(t); a.draw(t); b.draw(t); const p = E.back(seg(t, 1.16, 0.40), 1.7), e = E.io(seg(t, 1.56, 0.66), 3.3), S = 230 * clamp(p, 0, 2), cx = 1010, cy = 542, q0 = [[cx - S / 2, cy - S / 2], [cx + S / 2, cy - S / 2], [cx + S / 2, cy + S / 2], [cx - S / 2, cy + S / 2]], q = q0.map((v, i) => [mix(v[0] + 0.01 * i, PRINT0[i][0], e), mix(v[1], PRINT0[i][1], e)]);
    f.style.display = sh.style.display = t < 1.17 ? 'none' : ''; if (t < 1.17) return; f.style.transform = quad(734, 454, q); sh.style.transform = quad(734, 454, q.map(([x, y]) => [x + mix(26, 34, e), y + mix(17, 22, e)])); f.style.borderRadius = sh.style.borderRadius = `${mix(180, 0, Math.min(1, e * 1.4))}px / ${mix(111, 0, Math.min(1, e * 1.4))}px`;
    const m = 47 * e, wd = seg(t, 1.80, 0.2); box(art, m, m, 734 - 2 * m, 454 - 2 * m); box(mk, 0, 0, 734, 454); mk.style.opacity = 1 - seg(t, 1.62, 0.18); wood.style.opacity = wd;
  };
});
const BOTS = [['Warden', 'Runs your whole server.'], ['Posy', 'Makes it beautiful.'], ['Pip', 'Games, acorns, everything silly.'], ['Hum', 'Music for voice channels.'], ['Ace', 'Everything VALORANT.'], ['Livewire', 'Tells you the moment it happens.'], ['Almanac', 'Knows it, and remembers it.'], ['Lovebug', 'Little things for every pair.']];
BOTS.forEach(([n, s], i) => scene('P_l' + i, 1.2, (root) => { const a = new Line(root, n, { x: 550, y: 14, size: 116, align: 'center' }).at(0.0), b = new Line(root, s, { x: 550, y: 158, size: 50, weight: 500, align: 'center', track: -0.015, gap: 0.03, sfx: false, color: '#4a382b' }).at(0.12); return (t) => { a.draw(t); b.draw(t); }; }, { w: 1100, h: 250, clear: true }));

// ── G: apps. The middle print is this scene's first frame ───────────────────────────────────────────────────────────────────────────
const APPL = [['hum', 'Hum', 'Music for your calls', 60], ['watch', 'Watch Together', 'The same second, everybody', 60], ['squiggle', 'Squiggle', 'Draw it badly', 66], ['wires', 'Crossed Wires', 'Something else comes out', 66], ['fuse', 'Fuse', 'Find a word before it blows', 66], ['putt', 'Pocket Putt', 'Tiny golf, big arguments', 66], ['blend', 'Blend In', 'One of you is lying', 66], ['punchline', 'Punchline', 'Funniest answer wins', 66], ['lofi', 'Lofi', 'Study together', 60], ['whiteboard', 'Whiteboard', 'One board, everybody', 72]];
const ACC = { hum: '#ff5a9d', watch: '#ff4d4d', squiggle: '#ff9f1c', wires: '#8b5cf6', fuse: '#ff5a36', putt: '#22b573', blend: '#14b8c4', punchline: '#ffb703', lofi: '#7a5cff', whiteboard: '#12b886' };
const GRAD = 'linear-gradient(100deg,#e0218a 0%,#a238e8 48%,#2f62f2 100%)';
scene('G0', 0.1, (root) => { el(root, `position:absolute;inset:0;background:${GRAD}`); const l = new Line(root, 'And apps.', { x: 960, y: 372, size: 300, color: '#fff', align: 'center', sfx: false }).at(-5); return (t) => l.draw(t); });
scene('G', 13.6, (root) => {
  const bg = el(root, `position:absolute;inset:0;background:${GRAD}`), l0 = new Line(root, 'And apps.', { x: 960, y: 372, size: 300, color: '#fff', align: 'center', sfx: false }).at(-5, 0.20); const T0 = 0.72, ST = 0.74, items = APPL.map(([s, n, d, k], i) => {
    const t0 = T0 + i * ST, ly = el(root, 'position:absolute;inset:0;overflow:hidden;display:none', 'mb'), fill = el(ly, `position:absolute;inset:0;background:${ACC[s]}`), c = new Clip(ly, s, k), sh = el(ly, 'position:absolute;left:0;right:0;bottom:0;height:640px;background:linear-gradient(transparent,rgba(14,9,16,.90) 58%,rgba(14,9,16,.97))'), mk = pic(ly, MARK(s === 'hum' ? 'hum' : s), 'border-radius:23%');
    const a = new Line(ly, n, { x: 96, y: 826, size: 148, color: '#fff' }).at(t0 + 0.20), b = new Line(ly, d, { x: 1824, y: 896, size: 46, weight: 500, color: 'rgba(255,255,255,.86)', align: 'right', track: -0.01, gap: 0.025, sfx: false }).at(t0 + 0.30); CUE(t0 - 0.16, 'pop', 0.85); CUE(t0 + 0.02, i % 3 === 1 ? 'slide' : 'open', 0.95); const P = [[960, 540], [1500, 420], [420, 560], [1320, 640], [960, 440], [560, 420], [1440, 520], [960, 600], [480, 480], [1400, 400]][i]; return { t0, ly, c, mk, a, b, P, s, k, sh, fill };
  });
  // three channels that are a live game
  const T1 = T0 + 10 * ST + 0.10, w2 = el(root, 'position:absolute;inset:0;overflow:hidden;display:none'), wall = new Wall(w2, 240, -300, -100), head = new Line(w2, 'Live game channels.', { x: 960, y: 140, size: 156, align: 'center' }).at(T1 + 0.16, T1 + 2.10), G3 = [['clutch', 'Clutch', 'VALORANT'], ['overworld', 'Overworld', 'Minecraft'], ['dropzone', 'Dropzone', 'Fortnite']].map(([s, n, g], i) => { const p = new Panel(w2, null, { bg: '#111' }), c = new Clip(p.e, s, 66), a = new Line(w2, n, { x: 96 + i * 588, y: 742, size: 78 }).at(T1 + 0.62 + i * 0.15, T1 + 2.14), b = new Line(w2, g, { x: 99 + i * 588, y: 836, size: 42, weight: 500, color: '#6a5342', track: -0.01, sfx: false }).at(T1 + 0.72 + i * 0.15, T1 + 2.14); CUE(T1 + 0.28 + i * 0.15, 'card', 0.9); return { p, c, a, b, i }; }); CUE(T1 - 0.02, 'whoosh', 0.9);
  // or your own
  const T2 = T1 + 2.44, own = new Line(w2, 'Or make your own.', { x: 960, y: 446, size: 190, align: 'center' }).at(T2 + 0.12, T2 + 0.96), bot = new Line(w2, 'A bot. No code.', { x: 130, y: 334, size: 116 }).at(T2 + 1.26, T2 + 2.56), ap = new Line(w2, 'An app. Any web page.', { x: 130, y: 612, size: 116 }).at(T2 + 1.74, T2 + 2.58);
  const bm = pic(w2, A + 'app/cubbly-bear.png', ''), bt = el(w2, `position:absolute;background:${BROWN}`, 'mb'), url = el(w2, 'position:absolute;background:#fff;overflow:hidden;font:600 40px SF;color:#241910;white-space:nowrap;letter-spacing:-.01em', 'mb'), ut = el(url, 'position:absolute;left:44px;top:50%;transform:translateY(-50%)'); w2.append(bm); CUE(T2 + 1.20, 'pop'); CUE(T2 + 1.78, 'pop'); CUE(T2 + 1.92, 'type', 0.7);
  return (t) => {
    l0.draw(t); items.forEach((q, i) => {
      const nx = items[i + 1]?.t0 ?? T1 + 0.1, on = t >= q.t0 - 0.20 && t < nx + 0.42; q.ly.style.display = on ? '' : 'none'; if (!on) return; const pop = E.back(seg(t, q.t0 - 0.20, 0.26), 1.8), e = E.io(seg(t, q.t0, 0.42), 3.1), S = 250 * clamp(pop, 0, 2), [cx, cy] = q.P, R = mix(S * 0.23, 0, e);
      const push = E.io(seg(t, nx, 0.42), 3.1), k = 1 + 0.10 * push; q.ly.style.transformOrigin = '50% 50%'; const L = mix(cx - S / 2, 0, e), T = mix(cy - S / 2, 0, e), Rr = mix(1920 - cx - S / 2, 0, e), Bt = mix(1080 - cy - S / 2, 0, e); q.ly.style.clipPath = push ? '' : `inset(${T}px ${Rr}px ${Bt}px ${L}px round ${R}px)`; q.ly.style.transform = `scale(${k})`;
      const cw = 1920 - L - Rr, ch = 1080 - T - Bt, m = Math.max(cw, ch); box(q.mk, L + cw / 2 - m / 2, T + ch / 2 - m / 2, m, m); q.mk.style.opacity = 1 - seg(t, q.t0 + 0.10, 0.12); q.fill.style.opacity = 1; q.c.draw((t - q.t0 + 0.02) * 60 - (q.s === 'putt' ? 15 : 0)); q.c.e.style.transform = `scale(${mix(1.16, 1, E.out(seg(t, q.t0, 0.9), 3))})`; q.sh.style.opacity = seg(t, q.t0 + 0.16, 0.2); q.a.draw(t); q.b.draw(t);
    });
    w2.style.display = t < T1 - 0.05 ? 'none' : ''; if (t >= T1 - 0.05) {
      const up = E.io(seg(t, T1 - 0.05, 0.46), 3.2); w2.style.clipPath = up < 1 ? `inset(${(1 - up) * 1080}px 0 0 0)` : ''; wall.draw(t - T1, 0, (1 - up) * 160); head.draw(t); G3.forEach((q) => { const a = E.out(seg(t, T1 + 0.22 + q.i * 0.15, 0.62), 4), o = E.in(seg(t, T1 + 2.24 + q.i * 0.04, 0.30), 2.4); q.p.set({ x: 96 + q.i * 588, y: 382 + (1 - a) * 900 - o * 1300, w: 552, h: 311, r: 30, z: mix(150, 60, a), op: t < T1 + 0.2 || o >= 1 ? 0 : 1 }); q.c.draw((t - T1 - 0.4) * 34); q.a.draw(t); q.b.draw(t); });
      own.draw(t); bot.draw(t); ap.draw(t); const a = E.back(seg(t, T2 + 1.18, 0.42), 1.6), o = E.in(seg(t, T2 + 2.56, 0.26), 2.4), S = 210 * clamp(a, 0, 2) * (1 - o); box(bt, 1590 - S / 2, 400 - S / 2, S, S, S * 0.27); bm.style.width = S * 0.72 + 'px'; bm.style.left = 1590 - S * 0.36 + 'px'; bm.style.top = 400 - S * 0.31 + 'px'; bt.style.boxShadow = `${S * .11}px ${S * .07}px 6px rgba(80,55,40,.45)`;
      const u = E.back(seg(t, T2 + 1.74, 0.42), 1.3), wd = 470 * clamp(u, 0, 2) * (1 - o); box(url, 1700 - wd / 2 - 110, 622, wd, 110 * clamp(u * 1.3) * (1 - o * 0.4), 55); url.style.boxShadow = '22px 14px 7px rgba(80,55,40,.42)'; url.style.display = u <= 0 || o >= 1 ? 'none' : ''; const s = 'https://your-page'; ut.textContent = s.slice(0, Math.round(seg(t, T2 + 1.92, 0.42) * s.length));
    }
  };
});
