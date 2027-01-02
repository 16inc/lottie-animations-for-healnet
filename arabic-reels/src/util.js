export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)); export const mix = (a, b, k) => a + (b - a) * k;
export const smooth = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
export const E = { lin: (k) => k, in2: (k) => k * k, in3: (k) => k ** 3, in5: (k) => k ** 5, out3: (k) => 1 - (1 - k) ** 3, out5: (k) => 1 - (1 - k) ** 5, io3: (k) => (k < 0.5 ? 4 * k ** 3 : 1 - (2 - 2 * k) ** 3 / 2), io5: (k) => (k < 0.5 ? 16 * k ** 5 : 1 - (2 - 2 * k) ** 5 / 2), back: (k) => 1 + 2.4 * (k - 1) ** 3 + 1.4 * (k - 1) ** 2, hold: () => 0 };
/** value of a track of [time, value, ease into it] */
export function key(t, K) { if (t <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (t < K[i][0]) return mix(K[i - 1][1], K[i][1], E[K[i][2] ?? 'io5']((t - K[i - 1][0]) / (K[i][0] - K[i - 1][0]))); return K[K.length - 1][1]; }
/** how far along a move that starts at a and takes d */
export const run = (t, a, d, e = 'out5') => E[e](clamp((t - a) / d));
/** a knock: starts at once, rings out */
export const knock = (t, at, f = 9, decay = 7) => (t < at ? 0 : Math.exp(-(t - at) * decay) * Math.sin((t - at) * f * 2 * Math.PI));
/** up from 0, past 1, settles on 1 */
export const spring = (t, at, f = 2.6, decay = 8) => (t < at ? 0 : 1 - Math.exp(-(t - at) * decay) * Math.cos((t - at) * f * 2 * Math.PI));
