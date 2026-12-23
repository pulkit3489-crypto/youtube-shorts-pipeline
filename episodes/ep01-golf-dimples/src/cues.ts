// THE CONTRACT: Episode 1 Trial Reel — "The Dented Golf Ball" (Series: "Looks Stupid. Works." starring Pip)
// Five shots, ~14.5s vertical 9:16 (1080x1920, 30 fps). All cuts, camera keys, faces, and SFX follow words.json.
import words from './words.json';

export const FPS = 30;
const WD = words as { w: string; s: number; e: number }[];
const s = (i: number) => WD[Math.min(i, WD.length - 1)].s;
const e = (i: number) => WD[Math.min(i, WD.length - 1)].e;
export const DURATION = Math.round((e(WD.length - 1) + 0.85) * FPS) / FPS;

// Word indices for:
// 0:He 1:smashed 2:twenty 3:dents 4:into 5:a 6:brand-new 7:golf 8:ball.
// 9:Everyone 10:laughed. 11:Why 12:ruin 13:a 14:smooth 15:ball?
// 16:You 17:see, 18:smooth 19:balls 20:drag 21:a 22:giant 23:pocket 24:of 25:slow 26:air 27:behind 28:them.
// 29:Dents 30:trap 31:air 32:close, 33:shrinking 34:the 35:drag.
// 36:Ugly 37:ball. 38:Way 39:longer 40:flight.
export const T = {
  smashed: s(1),
  dents: s(3),
  laughed: s(10),
  ruin: s(12),
  smooth1: s(14),
  yousee: s(16),
  drag1: s(20),
  giant: s(22),
  slow: s(25),
  dents2: s(29),
  trap: s(30),
  shrinking: s(33),
  ugly: s(36),
  longer: s(39),
  flight: s(40),
};

const SHOT_WORDS = [0, 9, 16, 29, 36];

// ---------- maths ----------
export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
export const smooth = (u: number) => { const x = clamp(u); return x * x * (3 - 2 * x); };
export const prog = (t: number, a: number, b: number) => clamp((t - a) / (b - a));
export const sprog = (t: number, a: number, b: number) => smooth(prog(t, a, b));
export type V3 = [number, number, number];
export const rnd = (i: number) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
export const cutAt = (t: number) => (Math.floor(t * FPS) + 0.5) / FPS;

// ---------- cuts ----------
let CUTS_: number[] | null = null;
export const CUTS = () => (CUTS_ ??= SHOT_WORDS.map((i) => (i === 0 ? 0 : cutAt(s(i) - 0.08))));
export const shotNo = (t: number) => {
  const c = CUTS();
  let n = 1;
  for (let i = 0; i < c.length; i++) if (t >= c[i]) n = i + 1;
  return n;
};
export const cutOf = (n: number) => (n > CUTS().length ? DURATION : CUTS()[n - 1]);

// ---------- 3 separate physical sets laid far apart so shadows/cameras never collide ----------
// Set A (S1, S2): Sunlit golf fairway tee box at x = 0, z = 0
// Set B (S3, S4): Cool blue-violet aerodynamic wind-tunnel test bench at x = 80, z = 0
// Set C (S5):     Warm lamp-lit workshop trophy shelf (Ep 02 F1 plank tease!) at x = 160, z = 0
export const GOLF_POS: V3 = [0, 0, 0];
export const TUNNEL_POS: V3 = [80, 0, 0];
export const SHOP_POS: V3 = [160, 0, 0];

export const TEE_BALL_POS: V3 = [0.68, 0.28, -0.35];
export const TUNNEL_BALL_SMOOTH: V3 = [80, 1.32, -0.25];
export const TUNNEL_BALL_DIMPLED: V3 = [80, 1.32, -0.25];

// ---------- terrain (golf set) ----------
export const groundY = (x: number, z: number) => {
  if (Math.abs(x) > 45) return 0;
  const roll = 0.22 * Math.sin(x * 0.14 + 0.4) * Math.cos(z * 0.11 - 0.2) + 0.14 * Math.sin(x * 0.31 - z * 0.19);
  const backHill = sprog(z, -12, -38) * 3.8 + sprog(Math.hypot(x - 10, z + 26), 14, 2) * 1.4;
  // Flat tee box right around Pip and the golf ball
  const d = Math.hypot(x - 0.1, z + 0.2);
  return lerp(0, roll + backHill, sprog(d, 2.2, 5.5));
};

// ---------- times of day & LOCKED LIGHT palettes ----------
export type Tod = 'day' | 'tunnel' | 'shop';
export const todOf = (n: number): Tod => (n <= 2 ? 'day' : n <= 4 ? 'tunnel' : 'shop');

export type Pal = {
  sun: string; sunI: number; hemiTop: string; hemiBot: string; hemi: number;
  zen: string; hor: string; fog: string; elev: number; az: number; exp: number;
  fogNear: number; fogFar: number; cover: number; belly: string; cloud: string;
  amb: string; ambI: number;
};

const PALS: Record<Tod, Pal> = {
  // Rich mid-morning side-lit golf green (not washed out!)
  day: {
    sun: '#FFF0D2', sunI: 3.1, hemiTop: '#7B93F0', hemiBot: '#53447A', hemi: 0.92,
    zen: '#2556B8', hor: '#CFE1F2', fog: '#B7CEE2', elev: 0.56, az: 1.15, exp: 1.55,
    fogNear: 28, fogFar: 180, cover: 0.36, belly: '#BCC2D8', cloud: '#F6F4EF',
    amb: '#C8CEFF', ambI: 0.42,
  },
  // Deep violet-indigo wind tunnel with glowing cyan intake + warm overhead lamp
  tunnel: {
    sun: '#B8DEFF', sunI: 1.05, hemiTop: '#4954A8', hemiBot: '#211442', hemi: 0.58,
    zen: '#121836', hor: '#262452', fog: '#1B1A3B', fogNear: 12, fogFar: 46,
    elev: 0.65, az: -1.1, exp: 1.25, cover: 0.1, belly: '#222040', cloud: '#3A4068',
    amb: '#90A4FF', ambI: 0.38,
  },
  // Warm golden tungsten lamp-lit workshop with violet shadows (LOCKED LIGHT)
  shop: {
    sun: '#FFD19A', sunI: 1.15, hemiTop: '#564E94', hemiBot: '#23163D', hemi: 0.5,
    zen: '#1E1A36', hor: '#3A2844', fog: '#201830', fogNear: 14, fogFar: 44,
    elev: 0.72, az: 0.85, exp: 1.22, cover: 0.05, belly: '#322640', cloud: '#504060',
    amb: '#B89EFF', ambI: 0.34,
  },
};
export const palette = (t: number): Pal => PALS[todOf(shotNo(t))];
export const sunDir = (t: number): V3 => {
  const p = palette(t);
  return [Math.sin(p.az) * Math.cos(p.elev), Math.sin(p.elev), Math.cos(p.az) * Math.cos(p.elev)];
};

// ---------- camera (always moving, low wide lens, monotone Hermite) ----------
type Key = { t: number; p: V3; l: V3; f: number; r?: number; cut?: boolean; fd?: number; ap?: number; near?: number };
const K = (): Key[] => {
  const c = (n: number) => cutOf(n);
  const end = (n: number) => cutOf(n + 1);
  return [
    // S1 HOOK: Low over fairway grass behind golf ball on tee, Pip stepping in & smashing with mallet
    { t: c(1), p: [1.35, 0.72, 2.75], l: [0.18, 0.78, -0.35], f: 52, cut: true, ap: 9, fd: 2.9 },
    { t: T.smashed, p: [1.18, 0.68, 2.15], l: [0.35, 0.62, -0.32], f: 50, ap: 10, fd: 2.35 },
    { t: end(1), p: [0.98, 0.64, 1.98], l: [0.46, 0.56, -0.35], f: 48, ap: 11, fd: 2.18 },

    // S2 RIDICULE: Close medium on Pip with "SMOOTH = FAST?" chalkboard behind him
    { t: c(2), p: [-0.95, 1.24, 2.95], l: [0.02, 1.18, -0.35], f: 45, cut: true, ap: 13, fd: 3.15 },
    { t: T.ruin, p: [-0.62, 1.18, 2.48], l: [0.06, 1.2, -0.3], f: 43, ap: 14, fd: 2.65 },
    { t: end(2), p: [-0.45, 1.16, 2.28], l: [0.08, 1.22, -0.3], f: 42, ap: 14, fd: 2.45 },

    // S3 PROOF (Smooth ball): Wide-ish side view across glowing wind tunnel — giant turbulent red wake trailing right!
    { t: c(3), p: [80.15, 1.56, 3.65], l: [80.18, 1.26, -0.25], f: 48, cut: true, ap: 9, fd: 3.9 },
    { t: T.giant, p: [80.42, 1.48, 3.05], l: [80.42, 1.28, -0.25], f: 46, ap: 10, fd: 3.3 },
    { t: end(3), p: [80.58, 1.44, 2.8], l: [80.52, 1.28, -0.25], f: 45, ap: 10, fd: 3.05 },

    // S4 MECHANISM (Dimpled ball): Push closer in as cyan-gold laminar flow hugs tight & Pip leans in shocked!
    { t: c(4), p: [79.15, 1.5, 3.25], l: [80.02, 1.28, -0.25], f: 46, cut: true, ap: 10, fd: 3.5 },
    { t: T.trap, p: [79.55, 1.44, 2.65], l: [80.12, 1.28, -0.25], f: 43, ap: 12, fd: 2.85 },
    { t: end(4), p: [79.72, 1.4, 2.38], l: [80.18, 1.29, -0.25], f: 42, ap: 12, fd: 2.6 },

    // S5 CLOSER + EP 02 TEASE: Warm lamp-lit workshop bench — Pip grins beside trophy golf ball & "EP 02: F1 PLANK"
    { t: c(5), p: [159.35, 1.55, 3.18], l: [160.1, 1.2, -0.35], f: 47, cut: true, ap: 10, fd: 3.3 },
    { t: T.longer, p: [160.38, 1.32, 2.62], l: [160.58, 1.08, -0.35], f: 45, ap: 11, fd: 2.75 },
    { t: DURATION, p: [160.58, 1.28, 2.32], l: [160.68, 1.06, -0.35], f: 43, ap: 12, fd: 2.45 },
  ];
};

let KEYS: Key[] | null = null;
const keys = () => (KEYS ??= K());

const herm = (ks: Key[], t: number, get: (k: Key) => number) => {
  if (t <= ks[0].t) return get(ks[0]);
  if (t >= ks[ks.length - 1].t) return get(ks[ks.length - 1]);
  let i = 0;
  while (i < ks.length - 2 && t > ks[i + 1].t) i++;
  const k0 = ks[i], k1 = ks[i + 1], h = k1.t - k0.t, u = (t - k0.t) / h;
  const d = (j: number) => {
    if (j <= 0 || j >= ks.length - 1) return 0;
    const a = (get(ks[j]) - get(ks[j - 1])) / (ks[j].t - ks[j - 1].t);
    const b = (get(ks[j + 1]) - get(ks[j])) / (ks[j + 1].t - ks[j].t);
    return a * b <= 0 ? 0 : (2 * a * b) / (a + b);
  };
  const m0 = d(i) * h, m1 = d(i + 1) * h, u2 = u * u, u3 = u2 * u;
  return (2 * u3 - 3 * u2 + 1) * get(k0) + (u3 - 2 * u2 + u) * m0 + (-2 * u3 + 3 * u2) * get(k1) + (u3 - u2) * m1;
};

const shotOf = (t: number) => {
  const ks = keys();
  let a = 0;
  for (let i = 0; i < ks.length; i++) if (ks[i].cut && ks[i].t <= t) a = i;
  let b = ks.length;
  for (let i = a + 1; i < ks.length; i++) if (ks[i].cut) { b = i; break; }
  return ks.slice(a, b);
};

export const shotStart = (t: number) => shotOf(t)[0].t;
export const camAt = (t: number) => {
  const ks = shotOf(t);
  const gg = (f: (k: Key) => number) => herm(ks, t, f);
  const p: V3 = [gg((k) => k.p[0]), gg((k) => k.p[1]), gg((k) => k.p[2])];
  const l: V3 = [gg((k) => k.l[0]), gg((k) => k.l[1]), gg((k) => k.l[2])];
  // Subtle micro impact jolt right on "smashed"
  const jt = t - T.smashed;
  if (jt >= 0 && jt < 0.22) {
    const j = Math.exp(-jt * 22) * Math.sin(jt * 75) * 0.045;
    p[1] += j;
    l[1] += j * 0.8;
  }
  const dist = Math.hypot(l[0] - p[0], l[1] - p[1], l[2] - p[2]);
  return { p, l, f: gg((k) => k.f), r: gg((k) => k.r ?? 0), ap: gg((k) => k.ap ?? 10), fd: gg((k) => k.fd ?? dist), near: ks[0].near ?? 0.05 };
};
