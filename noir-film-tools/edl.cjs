// the cut: shot, from, to. 100 bpm, a bar is 2.4 s, every cut lands on a beat.
exports.A = [['ident', 0, 12], ['enter', 0, 7.2], ['peek', 0, 4.8], ['street', 0, 4.8], ['drawer', 0, 4.8], ['file', 0, 7.2], ['think1', 0, 2.4], ['file', 7.2, 14.4], ['think2', 0, 2.4], ['file', 14.4, 24], ['board', 0, 7.2], ['dive', 0, 4.8]];

exports.B = [['home', 0, 9.6], ['live', 0, 4.8]];
/** the real game: how long, and when its night begins (bars of 2.4 s) */
exports.DAY = 11; exports.NIGHT = 10;
exports.G = [['game', 0, (exports.DAY + exports.NIGHT) * 2.4]];
exports.C = [['wide', 0, 4.8], ['out', 0, 9.6], ['end', 0, 9.6]];
exports.AB = [...exports.A, ...exports.B];
exports.ALL = [...exports.A, ...exports.B, ...(exports.G || []), ...exports.C];
/** where the music goes: [piece, from bar, bars, film time, level, lead in, fade out], and how long the last note rings on after the picture */
exports.cues = (cut) => { const at = (s, t) => { let T = 0; for (const [n, a, b] of cut) { if (n === s && t >= a - 1e-6 && t < b) return T + t - a; T += b - a; } return null; }; const g = at('ident', 2.4), c = [['detective', 0, 16, g, -17, 0, 0.02], ['detective', 8, 8, g + 16 * 2.4, -17, 0.02, 0.02], ['detective', 16, 4, g + 24 * 2.4, -17, 0.02, 0.6]]; c.push(['dream', 0, 3.35, at('dive', 0), -17, 0, 0.9]); const h = at('home', 2.4), day = at('game', 0) === null ? 5 : 5 + exports.DAY; for (let b = 0; b < day; b += 8) c.push(['cozy', 0, Math.min(8, day - b), h + b * 2.4, -16.5, b ? 0.03 : 0, b + 8 >= day ? 0.5 : 0.03]); if (at('game', 0) !== null) { const n = at('game', 0) + exports.DAY * 2.4, bars = exports.NIGHT + 2; c.push(['night', 0, bars, n, -15.5, 0, 0.9]); } if (at('out', 0) !== null) { c.push(['dream', 0, 3.6, at('out', 0), -17.5, 0, 0.6]); c.push(['detective', 16, 4, at('end', 1.2), -16, 0, 0]); } return [c, 1.2]; };
