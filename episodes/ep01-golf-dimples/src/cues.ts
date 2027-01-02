// THE CONTRACT: Episode 1 Trial Reel — "The Dented Golf Ball" (Series: "Looks Stupid. Works." starring Pip)
// Five cinematic scene beats, vertical 9:16. Render at native 30 fps so camera and character motion are not 12 fps duplicates.
import { getInputProps } from 'remotion';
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
const isEp01 = WD.length === 41;
const wi = (epIdx: number, pct: number) =>
  isEp01 ? epIdx : Math.min(WD.length - 1, Math.floor(WD.length * pct));

export const T = {
  smashed: s(wi(1, 0.03)),
  dents: s(wi(3, 0.08)),
  laughed: s(wi(10, 0.18)),
  ruin: s(wi(12, 0.24)),
  smooth1: s(wi(14, 0.30)),
  yousee: s(wi(16, 0.36)),
  drag1: s(wi(20, 0.45)),
  giant: s(wi(22, 0.50)),
  slow: s(wi(25, 0.58)),
  dents2: s(wi(29, 0.68)),
  trap: s(wi(30, 0.72)),
  shrinking: s(wi(33, 0.79)),
  ugly: s(wi(36, 0.87)),
  longer: s(wi(39, 0.94)),
  flight: s(wi(40, 0.98)),
};

const SHOT_WORDS = isEp01
  ? [0, 9, 16, 29, 36]
  : [0, wi(9, 0.16), wi(16, 0.36), wi(29, 0.68), wi(36, 0.86)];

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
type ThemeOverride = {
  id?: string;
  label?: string;
  bgHex?: string;
  accent?: string;
  captionStroke?: string;
  day?: Partial<Pal>;
  tunnel?: Partial<Pal>;
  shop?: Partial<Pal>;
};
export const palette = (t: number): Pal => {
  const tod = todOf(shotNo(t));
  const base = PALS[tod];
  const props = typeof getInputProps === 'function' ? (getInputProps() as { theme?: ThemeOverride }) : {};
  const override = props?.theme?.[tod];
  return override ? { ...base, ...override } : base;
};
export const sunDir = (t: number): V3 => {
  const p = palette(t);
  return [Math.sin(p.az) * Math.cos(p.elev), Math.sin(p.elev), Math.cos(p.az) * Math.cos(p.elev)];
};

// ---------- camera (cinematic per-episode & per-scene rigs, always moving, monotone Hermite) ----------
type Key = { t: number; p: V3; l: V3; f: number; r?: number; cut?: boolean; fd?: number; ap?: number; near?: number };
type CamRigProps = { episodeId?: string; rotationSlot?: number; backdrop?: string; theme?: { id?: string } };
type ShotTpl = {
  p0: V3; p1: V3; p2: V3;
  l0: V3; l1: V3; l2: V3;
  f0: number; f1: number; f2: number;
  r0: number; r1: number; r2: number;
  ap0: number; ap1: number; ap2: number;
  fd0: number; fd1: number; fd2: number;
};

const camHash = (s: string) => {
  let h = 2166136261;
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return Math.abs(h);
};

const getShotCameraText = (shot: number): string => {
  const props = typeof getInputProps === 'function' ? (getInputProps() as { shots?: Array<{ camera?: string }> }) : {};
  return String(props.shots?.[shot - 1]?.camera ?? '').toLowerCase();
};

// Map the director's natural-language shot list to the matching authored camera rig.
// The rig remains deterministic; the script decides whether the scene is overhead,
// profile, reverse, macro, Dutch, low-angle, wide or an orbiting reveal.
const cameraRigIndex = (shot: number, fallback: number, count: number, prevIdx = -1): number => {
  const c = getShotCameraText(shot);
  let pick: number;
  if (!c) {
    const safeFallback = fallback % count;
    pick = safeFallback === 5 ? Math.min(3, count - 1) : safeFallback;
  } else if (/directly above|vertical top.?down|90.?degree top.?down|plan view|bird.?s.?eye|top.?down|top down/.test(c)) {
    // Prefer elevated three-quarter over pure 90-deg flat card view unless explicitly forced;
    // keeps both flat 2D characters and the 3D hero prop readable in vertical 9:16.
    pick = Math.min(5, count - 1);
  } else if (/overhead|high.?angle|crane up|crane down/.test(c)) {
    pick = Math.min(3, count - 1);
  } else if (/dutch|canted|tilted horizon/.test(c)) {
    pick = Math.min(2, count - 1);
  } else if (/over.?the.?shoulder|reverse angle|reverse shot|behind the character|rear view|from behind/.test(c)) {
    pick = Math.min(1, count - 1);
  } else if (/right profile|from the right|camera-right|right side/.test(c)) {
    pick = Math.min(1, count - 1);
  } else if (/left profile|from the left|camera-left|left side|side.?on|side profile|profile|tracking side/.test(c)) {
    pick = Math.min(4, count - 1);
  } else if (/macro|extreme close|close.?up|insert|detail shot/.test(c)) {
    pick = count - 1;
  } else if (/worm.?s.?eye|floor.?level|low.?angle/.test(c)) {
    pick = 0;
  } else if (/wide|establishing|pull.?back/.test(c)) {
    pick = Math.min(3, count - 1);
  } else if (/split.?screen|side.?by.?side|comparison frame/.test(c)) {
    // Broad elevated rig keeps both compared states readable in a vertical frame.
    pick = Math.min(3, count - 1);
  } else if (/whip.?pan|fast pan|foreground wipe/.test(c)) {
    // Strong lateral/orbiting rig; use only when the narration motivates a transition.
    pick = Math.min(4, count - 1);
  } else if (/orbit|arc|three.?quarter|push.?in|dolly/.test(c)) {
    pick = Math.min(4, count - 1);
  } else if (/pov|subjective/.test(c)) {
    pick = Math.min(1, count - 1);
  } else {
    pick = fallback % count;
  }
  // Never repeat the exact same rig index on two adjacent shots.
  if (prevIdx >= 0 && pick === prevIdx) {
    pick = (pick + 1 + (shot % 2)) % count;
    if (pick === 5 && !/top.?down|bird.?s.?eye/.test(c)) pick = (pick + 1) % count;
  }
  return pick;
};

const getCamVariant = (): number => {
  const props = typeof getInputProps === 'function' ? (getInputProps() as CamRigProps) : {};
  if (typeof props.rotationSlot === 'number' && Number.isFinite(props.rotationSlot)) {
    return Math.abs(Math.floor(props.rotationSlot));
  }
  const key = `${props.episodeId || ''}|${props.backdrop || ''}|${props.theme?.id || ''}`;
  return key === '||' ? 0 : camHash(key);
};

const addBase = (base: V3, off: V3): V3 => [base[0] + off[0], base[1] + off[1], base[2] + off[2]];
const makeShot = (base: V3, t0: number, t1: number, t2: number, tpl: ShotTpl): Key[] => [
  { t: t0, p: addBase(base, tpl.p0), l: addBase(base, tpl.l0), f: tpl.f0, r: tpl.r0, cut: true, ap: tpl.ap0, fd: tpl.fd0 },
  { t: t1, p: addBase(base, tpl.p1), l: addBase(base, tpl.l1), f: tpl.f1, r: tpl.r1, ap: tpl.ap1, fd: tpl.fd1 },
  { t: t2, p: addBase(base, tpl.p2), l: addBase(base, tpl.l2), f: tpl.f2, r: tpl.r2, ap: tpl.ap2, fd: tpl.fd2 },
];

// 7 strongly differentiated cinematic rigs per shot — clear headroom, hero prop focus, and zero repetitive staging.
const S1_RIGS: ShotTpl[] = [
  // 0: Low crane sweep left -> center hero push (protects full head + ground contact)
  { p0: [-1.45, 0.72, 6.15], p1: [-0.25, 0.96, 5.25], p2: [0.32, 1.12, 4.65], l0: [0.18, 1.18, -0.45], l1: [0.22, 1.12, -0.38], l2: [0.28, 1.08, -0.35], f0: 56, f1: 52, f2: 49, r0: -0.025, r1: -0.01, r2: 0, ap0: 8, ap1: 10, ap2: 11, fd0: 6.4, fd1: 5.5, fd2: 4.9 },
  // 1: Wide right-to-left parallax slider (reveals full backdrop skyline & grounded feet)
  { p0: [2.15, 1.62, 6.35], p1: [0.85, 1.34, 5.45], p2: [0.05, 1.14, 4.78], l0: [0.12, 1.24, -0.65], l1: [0.20, 1.14, -0.45], l2: [0.28, 1.06, -0.35], f0: 58, f1: 53, f2: 50, r0: 0.022, r1: 0.008, r2: 0, ap0: 9, ap1: 10, ap2: 12, fd0: 6.8, fd1: 5.7, fd2: 5.0 },
  // 2: Dramatic Dutch-angle low hero punch-in
  { p0: [1.15, 0.68, 5.75], p1: [0.58, 0.92, 4.92], p2: [0.26, 1.05, 4.42], l0: [0.20, 1.12, -0.45], l1: [0.26, 1.08, -0.35], l2: [0.32, 1.04, -0.35], f0: 55, f1: 50, f2: 47, r0: -0.048, r1: -0.02, r2: 0.0, ap0: 8, ap1: 9.5, ap2: 11, fd0: 6.0, fd1: 5.1, fd2: 4.6 },
  // 3: High-to-low descending crane establishing shot (shows full world geography)
  { p0: [-0.95, 3.15, 6.85], p1: [-0.25, 2.05, 5.68], p2: [0.32, 1.24, 4.82], l0: [0.18, 1.28, -0.8], l1: [0.24, 1.14, -0.5], l2: [0.30, 1.06, -0.35], f0: 59, f1: 54, f2: 50, r0: 0.015, r1: 0, r2: 0, ap0: 9, ap1: 11, ap2: 12, fd0: 7.4, fd1: 5.9, fd2: 5.0 },
  // 4: Three-quarter side tracking glide
  { p0: [-2.25, 1.38, 5.55], p1: [-0.95, 1.22, 4.95], p2: [0.12, 1.12, 4.48], l0: [0.22, 1.16, -0.52], l1: [0.26, 1.10, -0.4], l2: [0.32, 1.05, -0.35], f0: 56, f1: 51, f2: 48, r0: 0.032, r1: 0.012, r2: 0, ap0: 8.5, ap1: 10, ap2: 11, fd0: 5.9, fd1: 5.2, fd2: 4.7 },
  // 5: Elevated three-quarter inspection shot (keeps both character silhouette and ground layout legible)
  { p0: [0.65, 5.6, 3.2], p1: [0.45, 4.9, 2.75], p2: [0.32, 4.3, 2.35], l0: [0.28, 0.95, -0.35], l1: [0.28, 0.95, -0.35], l2: [0.28, 0.95, -0.35], f0: 58, f1: 55, f2: 53, r0: 0, r1: 0, r2: 0, ap0: 10, ap1: 11, ap2: 12, fd0: 6.2, fd1: 5.5, fd2: 4.9 },
  // 6: Macro hero insert with shallow framing and precise focus on the physical subject
  { p0: [0.78, 0.78, 2.35], p1: [0.72, 0.70, 2.02], p2: [0.68, 0.64, 1.78], l0: [0.68, 0.34, -0.35], l1: [0.68, 0.32, -0.35], l2: [0.68, 0.30, -0.35], f0: 40, f1: 37, f2: 35, r0: 0, r1: 0, r2: 0, ap0: 3.4, ap1: 3.0, ap2: 2.6, fd0: 2.6, fd1: 2.2, fd2: 1.9 },
];

const S2_RIGS: ShotTpl[] = [
  // 0: Reverse-angle right medium push (chalkboard readable)
  { p0: [1.18, 1.56, 4.88], p1: [0.68, 1.44, 4.35], p2: [0.32, 1.34, 3.98], l0: [0.18, 1.32, -0.5], l1: [0.18, 1.28, -0.45], l2: [0.16, 1.26, -0.45], f0: 51, f1: 48, f2: 46, r0: 0.02, r1: 0.008, r2: 0, ap0: 11, ap1: 12, ap2: 13, fd0: 5.1, fd1: 4.6, fd2: 4.2 },
  // 1: Low-angle reaction arc left -> center
  { p0: [-1.05, 1.12, 4.78], p1: [-0.45, 1.24, 4.32], p2: [-0.08, 1.30, 3.96], l0: [0.22, 1.34, -0.5], l1: [0.20, 1.28, -0.45], l2: [0.18, 1.26, -0.45], f0: 50, f1: 47, f2: 45, r0: -0.028, r1: -0.01, r2: 0, ap0: 10, ap1: 12, ap2: 13, fd0: 5.0, fd1: 4.5, fd2: 4.2 },
  // 2: High authority-overlook glide down
  { p0: [0.45, 2.08, 5.12], p1: [0.05, 1.66, 4.54], p2: [-0.22, 1.38, 4.08], l0: [0.16, 1.36, -0.55], l1: [0.18, 1.28, -0.45], l2: [0.18, 1.26, -0.45], f0: 53, f1: 49, f2: 46, r0: 0.018, r1: 0.005, r2: 0, ap0: 11, ap1: 12, ap2: 13, fd0: 5.4, fd1: 4.8, fd2: 4.3 },
  // 3: Classic left-to-right dolly with subtle pull
  { p0: [-0.88, 1.38, 4.18], p1: [-0.15, 1.40, 4.52], p2: [0.42, 1.44, 4.86], l0: [0.16, 1.28, -0.45], l1: [0.18, 1.30, -0.45], l2: [0.20, 1.32, -0.5], f0: 47, f1: 49, f2: 51, r0: -0.015, r1: 0, r2: 0.015, ap0: 12, ap1: 12, ap2: 11, fd0: 4.4, fd1: 4.7, fd2: 5.1 },
  // 4: Tense Dutch tilt medium-close
  { p0: [-0.52, 1.22, 4.55], p1: [-0.28, 1.30, 4.16], p2: [-0.12, 1.32, 3.88], l0: [0.20, 1.28, -0.45], l1: [0.18, 1.26, -0.45], l2: [0.18, 1.26, -0.45], f0: 49, f1: 46, f2: 44, r0: 0.032, r1: 0.014, r2: 0, ap0: 10, ap1: 11, ap2: 13, fd0: 4.8, fd1: 4.4, fd2: 4.1 },
  // 5: Direct bird's-eye layout shot for explaining the setup and spatial relationships
  { p0: [0.18, 7.4, 0.1], p1: [0.18, 6.9, 0.05], p2: [0.18, 6.5, -0.05], l0: [0.18, 1.25, -0.45], l1: [0.18, 1.25, -0.45], l2: [0.18, 1.25, -0.45], f0: 59, f1: 57, f2: 55, r0: 0, r1: 0, r2: 0, ap0: 11, ap1: 12, ap2: 13, fd0: 7.0, fd1: 6.5, fd2: 6.0 },
  // 6: Tight reaction/detail insert on the hands and the hero object
  { p0: [0.48, 0.92, 2.45], p1: [0.42, 0.88, 2.18], p2: [0.36, 0.84, 1.95], l0: [0.18, 1.05, -0.35], l1: [0.18, 1.05, -0.35], l2: [0.18, 1.05, -0.35], f0: 39, f1: 36, f2: 34, r0: 0.01, r1: 0, r2: 0, ap0: 3.4, ap1: 3.0, ap2: 2.6, fd0: 2.5, fd1: 2.2, fd2: 1.9 },
];

const S3_RIGS: ShotTpl[] = [
  // 0: Tense right-side low arc (shows rival build failing)
  { p0: [0.95, 1.28, 5.75], p1: [0.35, 1.46, 5.25], p2: [-0.12, 1.54, 4.85], l0: [-0.04, 1.32, -0.3], l1: [-0.02, 1.34, -0.3], l2: [0.02, 1.32, -0.3], f0: 52, f1: 49, f2: 47, r0: -0.025, r1: -0.01, r2: 0, ap0: 8.5, ap1: 10, ap2: 11, fd0: 5.9, fd1: 5.4, fd2: 5.0 },
  // 1: High lab diagnostic push-in
  { p0: [-0.65, 2.22, 5.95], p1: [-0.22, 1.82, 5.38], p2: [0.08, 1.52, 4.92], l0: [-0.08, 1.36, -0.32], l1: [-0.02, 1.34, -0.3], l2: [0.06, 1.32, -0.3], f0: 53, f1: 50, f2: 47, r0: 0.02, r1: 0.008, r2: 0, ap0: 9, ap1: 10, ap2: 11, fd0: 6.2, fd1: 5.6, fd2: 5.1 },
  // 2: Left-to-right dramatic track with Dutch tilt
  { p0: [-1.12, 1.58, 5.68], p1: [-0.35, 1.52, 5.18], p2: [0.22, 1.46, 4.82], l0: [-0.06, 1.35, -0.3], l1: [0.02, 1.33, -0.3], l2: [0.08, 1.32, -0.3], f0: 51, f1: 49, f2: 46, r0: 0.036, r1: 0.015, r2: 0, ap0: 8.5, ap1: 9.5, ap2: 10.5, fd0: 5.9, fd1: 5.4, fd2: 5.0 },
  // 3: Dramatic dolly-zoom feel (push in while widening slightly)
  { p0: [0.18, 1.65, 5.92], p1: [0.08, 1.56, 5.22], p2: [-0.02, 1.48, 4.68], l0: [-0.04, 1.36, -0.3], l1: [0.0, 1.34, -0.3], l2: [0.04, 1.32, -0.3], f0: 47, f1: 50, f2: 54, r0: -0.018, r1: 0, r2: 0.012, ap0: 9, ap1: 10, ap2: 11, fd0: 6.1, fd1: 5.4, fd2: 4.9 },
  // 4: Low hero-under-ring tension shot
  { p0: [-0.88, 1.08, 5.55], p1: [-0.32, 1.32, 5.05], p2: [0.15, 1.48, 4.72], l0: [-0.06, 1.38, -0.3], l1: [0.0, 1.34, -0.3], l2: [0.06, 1.32, -0.3], f0: 52, f1: 49, f2: 47, r0: -0.03, r1: -0.012, r2: 0, ap0: 8.5, ap1: 9.5, ap2: 11, fd0: 5.8, fd1: 5.2, fd2: 4.9 },
  // 5: Overhead engineering inspection of the test bench and force path
  { p0: [0.0, 7.6, 0.2], p1: [0.0, 7.0, 0.1], p2: [0.0, 6.5, 0.0], l0: [0.0, 1.34, -0.3], l1: [0.0, 1.34, -0.3], l2: [0.0, 1.34, -0.3], f0: 60, f1: 58, f2: 56, r0: 0, r1: 0, r2: 0, ap0: 10, ap1: 11, ap2: 12, fd0: 7.2, fd1: 6.7, fd2: 6.2 },
  // 6: Macro inspection of the failing test component and its contact surface
  { p0: [0.2, 1.45, 3.05], p1: [0.12, 1.42, 2.82], p2: [0.05, 1.4, 2.62], l0: [0.0, 1.30, -0.3], l1: [0.0, 1.30, -0.3], l2: [0.0, 1.30, -0.3], f0: 38, f1: 35, f2: 33, r0: 0, r1: 0, r2: 0, ap0: 3.3, ap1: 2.9, ap2: 2.5, fd0: 2.8, fd1: 2.5, fd2: 2.2 },
];

const S4_RIGS: ShotTpl[] = [
  // 0: Triumphant left-to-right arc reveal (opposite of S3)
  { p0: [-1.18, 1.52, 5.52], p1: [-0.42, 1.48, 4.96], p2: [0.24, 1.46, 4.62], l0: [-0.18, 1.36, -0.3], l1: [-0.16, 1.34, -0.3], l2: [-0.12, 1.32, -0.3], f0: 51, f1: 48, f2: 46, r0: 0.022, r1: 0.008, r2: 0, ap0: 9, ap1: 11, ap2: 12, fd0: 5.7, fd1: 5.2, fd2: 4.8 },
  // 1: Low heroic rise reveal from right
  { p0: [0.85, 1.12, 5.42], p1: [0.22, 1.36, 4.88], p2: [-0.34, 1.50, 4.55], l0: [-0.14, 1.34, -0.3], l1: [-0.16, 1.34, -0.3], l2: [-0.18, 1.32, -0.3], f0: 50, f1: 48, f2: 45, r0: -0.025, r1: -0.008, r2: 0, ap0: 9, ap1: 10, ap2: 12, fd0: 5.6, fd1: 5.1, fd2: 4.75 },
  // 2: Clean crisp center-pull revealing full streamlines / FX
  { p0: [-0.38, 1.44, 4.52], p1: [-0.22, 1.52, 5.02], p2: [-0.05, 1.62, 5.48], l0: [-0.18, 1.34, -0.3], l1: [-0.16, 1.34, -0.3], l2: [-0.12, 1.32, -0.3], f0: 46, f1: 49, f2: 52, r0: 0, r1: 0, r2: 0, ap0: 10, ap1: 11, ap2: 12, fd0: 4.7, fd1: 5.2, fd2: 5.7 },
  // 3: High-to-eye-level smooth glide
  { p0: [0.52, 2.05, 5.58], p1: [-0.08, 1.68, 5.02], p2: [-0.46, 1.46, 4.64], l0: [-0.16, 1.38, -0.3], l1: [-0.18, 1.34, -0.3], l2: [-0.16, 1.32, -0.3], f0: 52, f1: 49, f2: 46, r0: -0.015, r1: 0, r2: 0, ap0: 9, ap1: 10, ap2: 12, fd0: 5.8, fd1: 5.2, fd2: 4.85 },
  // 4: Dynamic side orbit close-push
  { p0: [-0.95, 1.62, 5.38], p1: [-0.55, 1.48, 4.86], p2: [-0.22, 1.42, 4.52], l0: [-0.20, 1.36, -0.3], l1: [-0.16, 1.34, -0.3], l2: [-0.14, 1.32, -0.3], f0: 50, f1: 47, f2: 45, r0: 0.028, r1: 0.01, r2: 0, ap0: 9.5, ap1: 11, ap2: 12, fd0: 5.6, fd1: 5.05, fd2: 4.7 },
  // 5: Vertical top-down reveal of the mechanism's geometry and moving parts
  { p0: [-0.1, 7.5, 0.2], p1: [-0.1, 7.0, 0.1], p2: [-0.1, 6.4, 0.0], l0: [-0.16, 1.34, -0.3], l1: [-0.16, 1.34, -0.3], l2: [-0.16, 1.34, -0.3], f0: 60, f1: 58, f2: 55, r0: 0, r1: 0, r2: 0, ap0: 10, ap1: 11, ap2: 12, fd0: 7.1, fd1: 6.6, fd2: 6.1 },
  // 6: Extreme close-up on the mechanism's hidden feature and material detail
  { p0: [-0.12, 1.42, 2.9], p1: [-0.12, 1.40, 2.68], p2: [-0.12, 1.38, 2.5], l0: [-0.16, 1.32, -0.3], l1: [-0.16, 1.32, -0.3], l2: [-0.16, 1.32, -0.3], f0: 37, f1: 34, f2: 32, r0: 0, r1: 0, r2: 0, ap0: 3.0, ap1: 2.6, ap2: 2.3, fd0: 2.7, fd1: 2.4, fd2: 2.1 },
];

const S5_RIGS: ShotTpl[] = [
  // 0: Warm finale push-in with subtle left-to-right arc
  { p0: [-0.72, 1.62, 5.28], p1: [0.02, 1.48, 4.72], p2: [0.38, 1.42, 4.32], l0: [0.14, 1.26, -0.45], l1: [0.18, 1.24, -0.45], l2: [0.24, 1.20, -0.45], f0: 51, f1: 48, f2: 46, r0: -0.016, r1: 0, r2: 0.01, ap0: 9, ap1: 10.5, ap2: 12, fd0: 5.5, fd1: 4.9, fd2: 4.5 },
  // 1: Right-to-left trophy hero orbit
  { p0: [1.02, 1.56, 5.22], p1: [0.35, 1.46, 4.68], p2: [-0.18, 1.40, 4.35], l0: [0.16, 1.25, -0.45], l1: [0.20, 1.22, -0.45], l2: [0.22, 1.20, -0.45], f0: 50, f1: 48, f2: 46, r0: 0.018, r1: 0.005, r2: 0, ap0: 9.5, ap1: 11, ap2: 12, fd0: 5.5, fd1: 4.9, fd2: 4.55 },
  // 2: Low heroic rise onto trophies + plaques
  { p0: [-0.25, 1.08, 5.15], p1: [0.08, 1.32, 4.66], p2: [0.26, 1.48, 4.28], l0: [0.16, 1.24, -0.45], l1: [0.20, 1.22, -0.45], l2: [0.24, 1.20, -0.45], f0: 51, f1: 48, f2: 46, r0: 0, r1: 0, r2: 0, ap0: 9, ap1: 10.5, ap2: 12, fd0: 5.3, fd1: 4.85, fd2: 4.45 },
  // 3: Dramatic slow pull-back reveal of whole workshop
  { p0: [0.28, 1.38, 4.18], p1: [0.08, 1.50, 4.78], p2: [-0.12, 1.66, 5.38], l0: [0.22, 1.22, -0.45], l1: [0.18, 1.26, -0.45], l2: [0.14, 1.30, -0.45], f0: 46, f1: 49, f2: 52, r0: -0.01, r1: 0, r2: 0.012, ap0: 11, ap1: 10, ap2: 9, fd0: 4.4, fd1: 5.0, fd2: 5.6 },
  // 4: Crane down right-side showcase
  { p0: [0.78, 2.02, 5.35], p1: [0.32, 1.62, 4.76], p2: [0.08, 1.40, 4.34], l0: [0.18, 1.28, -0.45], l1: [0.20, 1.24, -0.45], l2: [0.24, 1.20, -0.45], f0: 52, f1: 48, f2: 46, r0: 0.02, r1: 0.008, r2: 0, ap0: 9, ap1: 11, ap2: 12, fd0: 5.6, fd1: 5.0, fd2: 4.55 },
  // 5: Overhead workshop layout shot before the final reveal
  { p0: [0.1, 7.4, 0.25], p1: [0.1, 6.9, 0.1], p2: [0.1, 6.4, -0.05], l0: [0.2, 1.24, -0.45], l1: [0.2, 1.24, -0.45], l2: [0.2, 1.24, -0.45], f0: 59, f1: 57, f2: 55, r0: 0, r1: 0, r2: 0, ap0: 11, ap1: 12, ap2: 13, fd0: 7.0, fd1: 6.5, fd2: 6.0 },
  // 6: Close-up payoff insert on the winning object and Kiggy's hand gesture
  { p0: [0.32, 1.18, 2.95], p1: [0.28, 1.16, 2.72], p2: [0.24, 1.14, 2.5], l0: [0.2, 1.2, -0.45], l1: [0.2, 1.2, -0.45], l2: [0.2, 1.2, -0.45], f0: 39, f1: 36, f2: 34, r0: 0, r1: 0, r2: 0, ap0: 3.4, ap1: 3.0, ap2: 2.6, fd0: 2.7, fd1: 2.4, fd2: 2.1 },
];

const K = (): Key[] => {
  const c = (n: number) => cutOf(n);
  const end = (n: number) => cutOf(n + 1);
  const v = getCamVariant();
  // Prime offsets + explicit adjacent deduplication ensure varied framing across consecutive shots
  const i1 = cameraRigIndex(1, v, S1_RIGS.length, -1);
  const i2 = cameraRigIndex(2, v * 2 + 1, S2_RIGS.length, i1);
  const i3 = cameraRigIndex(3, v * 3 + 2, S3_RIGS.length, i2);
  const i4 = cameraRigIndex(4, v * 4 + 3, S4_RIGS.length, i3);
  const i5 = cameraRigIndex(5, v * 2 + 4, S5_RIGS.length, i4);
  const s1 = S1_RIGS[i1];
  const s2 = S2_RIGS[i2];
  const s3 = S3_RIGS[i3];
  const s4 = S4_RIGS[i4];
  const s5 = S5_RIGS[i5];

  return [
    ...makeShot(GOLF_POS, c(1), T.smashed, end(1), s1),
    ...makeShot(GOLF_POS, c(2), T.ruin, end(2), s2),
    ...makeShot(TUNNEL_POS, c(3), T.giant, end(3), s3),
    ...makeShot(TUNNEL_POS, c(4), T.trap, end(4), s4),
    ...makeShot(SHOP_POS, c(5), T.longer, DURATION, s5),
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

const SHIP_RE = /^(ship|ships|boat|boats|cargo|vessel|vessels|freighter|tanker|cruiser|ferry|sail|sails|hull|bow|deck|captain|fleet|liner)$/i;
const OCEAN_RE = /^(ocean|sea|seas|water|waves|wave|harbor|harbour|port|dock|coast|shore|tide|tides|current|currents|storm|storms|seabed|bottom|deep|anchored)$/i;

type FocusBeat = { s: number; e: number; kind: 'ship' | 'ocean' };
let FOCUS_BEATS_: FocusBeat[] | null = null;
const focusBeats = (): FocusBeat[] => {
  if (FOCUS_BEATS_) return FOCUS_BEATS_;
  const out: FocusBeat[] = [];
  for (const wd of WD) {
    const clean = wd.w.toLowerCase().replace(/[^a-z]+/g, '');
    if (!clean) continue;
    if (SHIP_RE.test(clean)) out.push({ s: wd.s, e: wd.e, kind: 'ship' });
    else if (OCEAN_RE.test(clean)) out.push({ s: wd.s, e: wd.e, kind: 'ocean' });
  }
  FOCUS_BEATS_ = out;
  return out;
};

const focusWeight = (t: number, kind: 'ship' | 'ocean'): number => {
  let w = 0;
  for (const b of focusBeats()) {
    if (b.kind !== kind) continue;
    // Smooth director pan: begin 0.25s before word, hold briefly, ease back 0.85s after
    const enter = smooth((t - (b.s - 0.25)) / 0.45);
    const exit = 1 - smooth((t - (b.e + 0.35)) / 0.55);
    const val = Math.min(enter, exit);
    if (val > w) w = val;
  }
  return w;
};

export const shotStart = (t: number) => shotOf(t)[0].t;
export const camAt = (t: number) => {
  const ks = shotOf(t);
  const gg = (f: (k: Key) => number) => herm(ks, t, f);
  const p: V3 = [gg((k) => k.p[0]), gg((k) => k.p[1]), gg((k) => k.p[2])];
  const l: V3 = [gg((k) => k.l[0]), gg((k) => k.l[1]), gg((k) => k.l[2])];
  let fov = gg((k) => k.f);
  // Narration-driven camera pans during establishing outdoor shots (S1/S2)
  if (todOf(shotNo(t)) === 'day') {
    const sw = focusWeight(t, 'ship');
    const ow = focusWeight(t, 'ocean');
    if (sw > 0.001) {
      // Swing up & right toward the hero cargo ship in harbor backdrop
      p[0] = lerp(p[0], 1.15, sw * 0.72);
      p[1] = lerp(p[1], 1.75, sw * 0.72);
      p[2] = lerp(p[2], 5.6, sw * 0.65);
      l[0] = lerp(l[0], 2.55, sw * 0.82);
      l[1] = lerp(l[1], 1.55, sw * 0.82);
      l[2] = lerp(l[2], -11.5, sw * 0.82);
      fov = lerp(fov, 54, sw * 0.6);
    } else if (ow > 0.001) {
      // Pull higher & wider to reveal full ocean horizon + both ships
      p[0] = lerp(p[0], -0.35, ow * 0.55);
      p[1] = lerp(p[1], 2.25, ow * 0.75);
      p[2] = lerp(p[2], 6.3, ow * 0.75);
      l[0] = lerp(l[0], 0.25, ow * 0.55);
      l[1] = lerp(l[1], 1.05, ow * 0.7);
      l[2] = lerp(l[2], -11.0, ow * 0.75);
      fov = lerp(fov, 58, ow * 0.65);
    }
  }
  // Continuous director movement inside every shot: a restrained lateral orbit,
  // crane drift and dolly move keep the camera alive without making viewers dizzy.
  const sceneNo = shotNo(t);
  const sceneStart = cutOf(sceneNo);
  const sceneEnd = cutOf(sceneNo + 1);
  const sceneSpan = Math.max(0.25, sceneEnd - sceneStart);
  const u = clamp((t - sceneStart) / sceneSpan);
  const arc = Math.sin(Math.PI * u);
  const orbit = Math.sin(Math.PI * 2 * u + sceneNo * 0.83);
  p[0] += orbit * 0.11;
  p[1] += arc * 0.045;
  p[2] -= arc * 0.20;
  l[0] += orbit * 0.055;
  l[1] += arc * 0.025;

  // Punch in on meaningful narration words (impact, mechanism, and payoff).
  // WordBoundary timing makes the visual emphasis follow the actual narrator.
  const emphasisWords = new Set(['smashed', 'dents', 'dent', 'drag', 'giant', 'trap', 'traps', 'shrinking', 'shrink', 'break', 'broken', 'fail', 'fails', 'longer', 'flight', 'reveal', 'truth', 'impossible']);
  let emphasis = 0;
  for (const wd of WD) {
    const word = wd.w.toLowerCase().replace(/[^a-z]/g, '');
    if (!emphasisWords.has(word)) continue;
    const enter = smooth((t - (wd.s - 0.16)) / 0.22);
    const exit = 1 - smooth((t - (wd.e + 0.18)) / 0.30);
    emphasis = Math.max(emphasis, Math.min(enter, exit));
  }
  p[2] -= emphasis * 0.22;
  fov = lerp(fov, Math.max(38, fov - 2.2), emphasis);

  // Subtle micro impact jolt + quick snap-zoom on key story beats (hook impact, mechanism reveal, payoff).
  for (const [beatT, amp, fovPunch] of [[T.smashed, 0.045, 2.2], [T.trap, 0.032, 1.8], [T.longer, 0.026, 1.5]] as [number, number, number][]) {
    const jt = t - beatT;
    if (jt >= 0 && jt < 0.22) {
      const decay = Math.exp(-jt * 22);
      const j = decay * Math.sin(jt * 75) * amp;
      p[1] += j;
      l[1] += j * 0.8;
      fov -= decay * fovPunch;
    }
  }
  const dist = Math.hypot(l[0] - p[0], l[1] - p[1], l[2] - p[2]);
  return { p, l, f: fov, r: gg((k) => k.r ?? 0), ap: gg((k) => k.ap ?? 10), fd: gg((k) => k.fd ?? dist), near: ks[0].near ?? 0.05 };
};
