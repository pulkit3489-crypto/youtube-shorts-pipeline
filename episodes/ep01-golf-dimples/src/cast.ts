// Episode 1 Trial Reel cast: Pip in all 5 shots of "The Dented Golf Ball" ("Looks Stupid. Works.").
// Follows LOOK_MOTION.md: dead still between accents, wind-up -> fast move -> hold (act()), face changes on 1 frame.
import { CharSpec, FEET, PX } from './draw';
import { PIP } from './chars';
import { T, V3, shotNo, clamp, lerp, GOLF_POS, TUNNEL_POS, SHOP_POS } from './cues';

export type Actor = {
  id: string;
  spec: CharSpec;
  pos: V3;
  facing: 1 | -1;
  roll?: number;
  s?: number;
  noShadow?: boolean;
  lie?: boolean;
  air?: boolean;
  ground?: boolean;
  pivot?: number;
  deck?: 'boat' | 'gallery';
};

type F = Partial<CharSpec>;
const MOOD: Record<string, F> = {
  deadpan: { eyes: 'half', mouth: 'line', brow: 0.05, headRot: 0.08, headDY: 2, look: 0 },
  intent: { eyes: 'half', mouth: 'line', brow: 0.45, headRot: 0.06, headDY: 3, look: 0.5 },
  smug: { eyes: 'half', mouth: 'smirk', brow: 0.2, headRot: -0.1, headDY: -1, look: 0.3 },
  puzzled: { eyes: 'dot', mouth: 'squiggle', brow: -0.45, headRot: 0.16, headDY: 3, look: 0 },
  shock: { eyes: 'ring', mouth: 'o', brow: -0.55, headRot: -0.06, headDY: -2, look: 0.4 },
  grin: { eyes: 'arc', mouth: 'grin', brow: -0.25, headRot: -0.1, headDY: -2, look: 0 },
};

const face = (m: string, extra: F = {}): F => ({ ...MOOD[m], ...extra });
// Breathing only: ~1 px subtle rise every ~3 s
const life = (t: number, ph: number, k = 1): F => ({ __life: true, headDY: k * 1.0 * Math.sin(t * 2.1 + ph) } as F);
const mix = (base: CharSpec, ...fs: F[]): CharSpec => {
  const out = { ...base } as Record<string, unknown>;
  const adds: F[] = [];
  for (const f of fs) {
    if ((f as Record<string, unknown>).__life) { adds.push(f); continue; }
    for (const [k, v] of Object.entries(f)) out[k] = v;
  }
  for (const f of adds) {
    for (const [k, v] of Object.entries(f)) if (k !== '__life') out[k] = ((out[k] as number | undefined) ?? 0) + (v as number);
  }
  return out as CharSpec;
};
const beats = (t: number, list: [number, string, F?][]): F => {
  let cur: F = {};
  for (const [a, m, x] of list) if (t >= a) cur = face(m, x ?? {});
  return cur;
};
const ease = (x: number) => { const u = clamp(x); return u * u * (3 - 2 * u); };
const act = (t: number, at: number, wind = 0.28, hit = 0.12) =>
  t < at - wind ? 0 : t < at ? -0.22 * ease((t - (at - wind)) / wind) : -0.22 + 1.22 * (1 - (1 - clamp((t - at) / hit)) ** 3);

export const handWorld = (a: Actor, cam: V3, side: 'L' | 'R', fwd = 0.03): V3 => {
  const sp = a.spec as unknown as { armL: number; armR: number; bodyY?: number };
  const [hx, hy] = side === 'L'
    ? [90 + Math.sin(-sp.armL) * 80, 220 + Math.cos(-sp.armL) * 80 + (sp.bodyY ?? 0)]
    : [166 + Math.sin(sp.armR) * 80, 220 + Math.cos(-sp.armR) * 80 + (sp.bodyY ?? 0)];
  const yaw = Math.atan2(cam[0] - a.pos[0], cam[2] - a.pos[2]);
  const s = a.s ?? 1;
  const right = ((hx - 128) / PX) * s;
  const up = ((FEET - hy) / PX) * s;
  return [a.pos[0] + Math.cos(yaw) * right + Math.sin(yaw) * fwd, a.pos[1] + up, a.pos[2] - Math.sin(yaw) * right + Math.cos(yaw) * fwd];
};

export function castAt(t: number, _cam: V3): Actor[] {
  const n = shotNo(t);
  const out: Actor[] = [];
  const id = (name: string) => name + n;

  switch (n) {
    case 1: {
      // S1 Hook: Pip on fairway tee box smashing dents into a brand-new ball with a mallet (gavel)
      const hit = act(t, T.smashed, 0.28, 0.11);
      out.push({
        id: id('pip'),
        pos: [GOLF_POS[0] - 0.05, 0, GOLF_POS[2] - 0.35],
        facing: 1,
        ground: true,
        spec: mix(
          PIP,
          beats(t, [
            [0, 'intent', { look: 0.45 }],
            [T.smashed, 'smug', { look: 0.55, brow: 0.35 }],
          ]),
          {
            propR: 'gavel',
            armR: lerp(2.25, 0.88, hit),
            bendR: lerp(38, 12, hit),
            armL: lerp(0.32, 0.52, hit),
            lean: lerp(-0.04, 0.16, hit),
          },
          life(t, 0.2),
        ),
      });
      break;
    }
    case 2: {
      // S2 Ridicule: Close medium in front of "SMOOTH = FAST?" chalkboard
      const shrug = act(t, T.ruin, 0.26, 0.18);
      out.push({
        id: id('pip'),
        pos: [GOLF_POS[0] + 0.05, 0, GOLF_POS[2] - 0.3],
        facing: 1,
        ground: true,
        spec: mix(
          PIP,
          beats(t, [
            [0, 'smug', { look: 0.2 }],
            [T.ruin, 'puzzled', { look: 0.1 }],
          ]),
          {
            armL: lerp(0.28, 0.95, shrug),
            armR: lerp(0.28, 0.95, shrug),
            bendL: lerp(20, 62, shrug),
            bendR: lerp(20, 62, shrug),
          },
          life(t, 0.5),
        ),
      });
      break;
    }
    case 3: {
      // S3 Proof: Wind-tunnel bench — Pip behind bench on left, smooth ball trails giant turbulent red wake
      out.push({
        id: id('pip'),
        pos: [TUNNEL_POS[0] - 0.92, 0.14, TUNNEL_POS[2] - 1.12],
        facing: 1,
        ground: true,
        s: 0.96,
        spec: mix(
          PIP,
          beats(t, [
            [0, 'intent', { look: 0.65 }],
            [T.giant, 'deadpan', { look: 0.72, brow: -0.25 }],
          ]),
          { armR: 0.62, bendR: 35, armL: 0.3, lean: 0.06 },
          life(t, 0.9),
        ),
      });
      break;
    }
    case 4: {
      // S4 Mechanism: Dimpled ball swaps in — Pip reacts with signature shock cleanly clear of streamlines!
      const leanIn = act(t, T.trap + 0.35, 0.28, 0.18);
      out.push({
        id: id('pip'),
        pos: [TUNNEL_POS[0] - 0.9, 0.14, TUNNEL_POS[2] - 1.12],
        facing: 1,
        ground: true,
        s: 0.96,
        spec: mix(
          PIP,
          beats(t, [
            [0, 'intent', { look: 0.65 }],
            [T.trap, 'shock', { look: 0.65 }],
          ]),
          {
            armR: lerp(0.55, 1.12, leanIn),
            bendR: lerp(28, 52, leanIn),
            armL: 0.35,
            lean: lerp(0.04, 0.14, leanIn),
          },
          life(t, 1.3),
        ),
      });
      break;
    }
    case 5: {
      // S5 Closer + Ep 02 Tease: Lamp-lit workshop trophy shelf with Pip cleanly behind bench
      const point = act(t, T.longer, 0.28, 0.16);
      out.push({
        id: id('pip'),
        pos: [SHOP_POS[0] - 0.46, 0.14, SHOP_POS[2] - 1.08],
        facing: 1,
        ground: true,
        s: 0.96,
        spec: mix(
          PIP,
          beats(t, [
            [0, 'smug', { look: 0.4 }],
            [T.longer, 'grin', { look: 0.5 }],
          ]),
          {
            armR: lerp(0.42, 1.32, point),
            bendR: lerp(26, 20, point),
            armL: 0.28,
            lean: lerp(0.02, 0.06, point),
          },
          life(t, 0.4),
        ),
      });
      break;
    }
  }
  return out;
}
