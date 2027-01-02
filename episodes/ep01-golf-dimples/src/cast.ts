// Episode 1 Trial Reel cast: Pip in all 5 shots of "The Dented Golf Ball" ("Looks Stupid. Works.").
// Follows LOOK_MOTION.md: dead still between accents, wind-up -> fast move -> hold (act()), face changes on 1 frame.
import { getInputProps } from 'remotion';
import { CharSpec, Hat, Prop, FEET, PX } from './draw';
import { KIGGY } from './chars';
import { getShotAssetSpecifications, getShotAnimation } from './shotAssets';
import { T, V3, shotNo, cutOf, clamp, lerp, GOLF_POS, TUNNEL_POS, SHOP_POS } from './cues';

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

type NpcInput = {
  role?: string;
  name?: string;
  outfit?: string;
  hat?: string;
  coat?: string;
  trousers?: string;
  accent?: string;
  glasses?: boolean;
  mustache?: boolean;
  prop?: string;
};

const ALLOWED_OUTFITS = new Set([
  'suit', 'tweed', 'uniform', 'apron', 'overalls', 'tunic', 'waiter', 'sport', 'lady', 'gent', 'doctor', 'sweeper',
]);
const ALLOWED_HATS = new Set([
  'top', 'bowler', 'cap', 'fedora', 'workcap', 'visor', 'peaked', 'chef', 'porkpie', 'none',
]);
const ALLOWED_PROPS = new Set([
  'paper', 'planner', 'pointer', 'mug', 'sign', 'book', 'stick', 'none',
]);
const FORBIDDEN_HEX = new Set(['#f5d245', '#1e6b38', '#92c96b', '#83be3f']);

const DEFAULT_NPCS: Required<Pick<NpcInput, 'role' | 'outfit' | 'hat' | 'coat' | 'trousers' | 'accent' | 'glasses' | 'mustache' | 'prop'>>[] = [
  { role: 'authority', outfit: 'suit', hat: 'top', coat: '#3A3F52', trousers: '#262A36', accent: '#9E3A42', glasses: true, mustache: true, prop: 'planner' },
  { role: 'rival', outfit: 'overalls', hat: 'cap', coat: '#7A3636', trousers: '#2B2D36', accent: '#C98D52', glasses: false, mustache: false, prop: 'paper' },
  { role: 'crowd', outfit: 'apron', hat: 'workcap', coat: '#586170', trousers: '#36363D', accent: '#D6C5B0', glasses: false, mustache: false, prop: 'mug' },
];

const safeHex = (val: string | undefined, fallback: string) => {
  const v = (val || '').trim();
  if (!/^#[0-9a-fA-F]{6}$/.test(v) || FORBIDDEN_HEX.has(v.toLowerCase())) return fallback;
  return v.toUpperCase();
};

const buildNpcSpec = (idx: number, t: number): CharSpec => {
  const props = typeof getInputProps === 'function' ? (getInputProps() as { npcCast?: NpcInput[] }) : {};
  const fb = DEFAULT_NPCS[idx];
  const assetCharacters = getShotAssetSpecifications(t)?.characters ?? [];
  const role = ['authority', 'rival', 'crowd'][idx];
  const described = assetCharacters.find((character) => {
    const label = (character.name_or_role || '').toLowerCase();
    return !/kiggy|hero|main character/.test(label) && label.includes(role);
  }) ?? assetCharacters.filter((character) => !/kiggy|hero|main character/i.test(character.name_or_role || ''))[idx];
  const description = [described?.appearance_and_proportions, described?.clothing_and_colors, described?.surface_texture, described?.style].filter(Boolean).join(' ').toLowerCase();
  const namedColors: Record<string, string> = { red: '#B94747', blue: '#4169A1', navy: '#28344F', green: '#477C52', yellow: '#D5AC42', orange: '#C97936', purple: '#76518E', brown: '#76513B', black: '#30313A', white: '#E8E5DC', grey: '#777D86', gray: '#777D86', teal: '#3C8885' };
  const hexColors = description.match(/#[0-9a-f]{6}/gi) ?? [];
  const colorWords = Object.keys(namedColors).filter((name) => description.includes(name)).map((name) => namedColors[name]);
  const inferredColors = hexColors.length ? hexColors : colorWords;
  const inferredOutfit = [...ALLOWED_OUTFITS].find((value) => description.includes(value));
  const assetNpc: NpcInput = described ? {
    coat: inferredColors[0],
    accent: inferredColors[1],
    trousers: inferredColors[2],
    outfit: inferredOutfit,
    glasses: /glasses|spectacles/.test(description) || undefined,
    mustache: /mustache|moustache/.test(description) || undefined,
  } : {};
  const raw = {
    ...(props?.npcCast?.[idx] ?? {}),
    ...Object.fromEntries(Object.entries(assetNpc).filter(([, value]) => value !== undefined)),
  };
  const outfitRaw = (raw.outfit || fb.outfit).toLowerCase();
  const outfit = (ALLOWED_OUTFITS.has(outfitRaw) ? outfitRaw : fb.outfit) as CharSpec['outfit'];
  const hatRaw = (raw.hat || fb.hat).toLowerCase();
  const hat = (ALLOWED_HATS.has(hatRaw) ? hatRaw : fb.hat) as Hat;
  const propRaw = (raw.prop || fb.prop).toLowerCase();
  const propR = propRaw !== 'none' && ALLOWED_PROPS.has(propRaw) ? (propRaw as Prop) : undefined;
  return {
    coat: safeHex(raw.coat, fb.coat),
    trousers: safeHex(raw.trousers, fb.trousers),
    accent: safeHex(raw.accent, fb.accent),
    outfit,
    hat,
    hatCol: safeHex(raw.coat, fb.coat),
    glasses: Boolean(raw.glasses ?? fb.glasses),
    mustache: Boolean(raw.mustache ?? fb.mustache),
    propR,
    headShape: idx === 0 ? 'squircle' : idx === 1 ? 'egg' : 'round',
    bodyShape: idx === 0 ? 'stout' : idx === 1 ? 'bell' : 'bean',
    eyes: 'half',
    mouth: 'line',
    brow: 0.1,
    armL: 0.25,
    armR: 0.35,
    legL: 0.04,
    legR: -0.04,
    bendL: 18,
    bendR: 22,
  };
};

type F = Partial<CharSpec>;
const MOOD: Record<string, F> = {
  deadpan: { eyes: 'half', mouth: 'line', brow: 0.05, headRot: 0.08, headDY: 2, look: 0 },
  intent: { eyes: 'half', mouth: 'line', brow: 0.45, headRot: 0.06, headDY: 3, look: 0.5 },
  smug: { eyes: 'half', mouth: 'smirk', brow: 0.2, headRot: -0.1, headDY: -1, look: 0.3 },
  puzzled: { eyes: 'dot', mouth: 'squiggle', brow: -0.45, headRot: 0.16, headDY: 3, look: 0 },
  shock: { eyes: 'ring', mouth: 'o', brow: -0.55, headRot: -0.06, headDY: -2, look: 0.4 },
  grin: { eyes: 'arc', mouth: 'grin', brow: -0.25, headRot: -0.1, headDY: -2, look: 0 },
  laugh: { eyes: 'arc', mouth: 'laughHold', brow: -0.35, headRot: -0.12, headDY: -2, look: 0.2 },
};

const face = (m: string, extra: F = {}): F => ({ ...MOOD[m], ...extra });
// Subtle rounded breathing so Kiggy feels alive without thrashing texture cache
const life = (t: number, ph: number, k = 1): F => ({ __life: true, headDY: Math.round(k * 1.0 * Math.sin(t * 2.1 + ph)) } as F);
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

const ALLOWED_KIGGY_TOOLS = new Set<Prop>([
  'gavel', 'pointer', 'telescope', 'rope', 'pencil', 'chalk', 'bucket', 'stick', 'planner', 'flag', 'book', 'paper',
]);

const resolveKiggyTool = (): Prop => {
  const props = typeof getInputProps === 'function' ? (getInputProps() as { sceneAssets?: { kiggyTool?: string } }) : {};
  const raw = (props?.sceneAssets?.kiggyTool || 'gavel').toLowerCase() as Prop;
  return ALLOWED_KIGGY_TOOLS.has(raw) ? raw : 'gavel';
};

export function castAt(t: number, _cam: V3): Actor[] {
  const n = shotNo(t);
  const out: Actor[] = [];
  const id = (name: string) => name + n;
  const AUTH = buildNpcSpec(0, t);
  const RIVAL = buildNpcSpec(1, t);
  const CROWD = buildNpcSpec(2, t);
  const kiggyTool = resolveKiggyTool();

  switch (n) {
    case 1: {
      // S1 Hook: Kiggy front-left with topic-matched tool, Rival smug right-back, Authority skeptical left-back
      const hit = act(t, T.smashed, 0.28, 0.11);
      const isMallet = kiggyTool === 'gavel';
      out.push({
        id: id('pip'),
        pos: [GOLF_POS[0] - 0.05, 0, GOLF_POS[2] - 0.35],
        facing: 1,
        ground: true,
        spec: mix(
          KIGGY,
          beats(t, [
            [0, 'intent', { look: 0.45 }],
            [T.smashed, 'smug', { look: 0.55, brow: 0.35 }],
          ]),
          {
            propR: kiggyTool,
            armR: isMallet ? lerp(2.25, 0.88, hit) : lerp(1.28, 0.92, hit),
            bendR: isMallet ? lerp(38, 12, hit) : lerp(28, 18, hit),
            armL: lerp(0.32, 0.52, hit),
            lean: isMallet ? lerp(-0.04, 0.16, hit) : lerp(0.0, 0.08, hit),
          },
          life(t, 0.2),
        ),
      });
      out.push({
        id: id('auth'),
        pos: [GOLF_POS[0] - 0.96, 0, GOLF_POS[2] - 1.68],
        facing: 1,
        ground: true,
        s: 0.84,
        spec: mix(
          AUTH,
          beats(t, [
            [0, 'deadpan', { look: 0.5 }],
            [T.smashed, 'puzzled', { look: 0.55 }],
          ]),
          { armR: 0.58, bendR: 32, armL: 0.26 },
        ),
      });
      out.push({
        id: id('rival'),
        pos: [GOLF_POS[0] + 1.08, 0, GOLF_POS[2] - 1.48],
        facing: -1,
        ground: true,
        s: 0.85,
        spec: mix(
          RIVAL,
          beats(t, [
            [0, 'smug', { look: -0.45 }],
            [T.smashed, 'laugh', { look: -0.5 }],
          ]),
          { armL: 0.48, armR: 0.45, bendR: 40 },
        ),
      });
      break;
    }
    case 2: {
      // S2 Ridicule: Authority mocking, Rival grinning, Crowd witness laughing behind
      const shrug = act(t, T.ruin, 0.26, 0.18);
      out.push({
        id: id('pip'),
        pos: [GOLF_POS[0] + 0.05, 0, GOLF_POS[2] - 0.3],
        facing: 1,
        ground: true,
        spec: mix(
          KIGGY,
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
      out.push({
        id: id('auth'),
        pos: [GOLF_POS[0] + 1.14, 0, GOLF_POS[2] - 1.44],
        facing: -1,
        ground: true,
        s: 0.84,
        spec: mix(
          AUTH,
          beats(t, [
            [0, 'puzzled', { look: -0.45 }],
            [T.ruin, 'laugh', { look: -0.5 }],
          ]),
          { armL: 0.85, bendL: 35, armR: 0.42 },
        ),
      });
      out.push({
        id: id('rival'),
        pos: [GOLF_POS[0] - 1.06, 0, GOLF_POS[2] - 1.48],
        facing: 1,
        ground: true,
        s: 0.82,
        spec: mix(
          RIVAL,
          face('smug', { look: 0.45 }),
          { armR: 0.52, bendR: 36, armL: 0.45 },
        ),
      });
      out.push({
        id: id('folk'),
        pos: [GOLF_POS[0] + 0.58, 0, GOLF_POS[2] - 2.38],
        facing: -1,
        ground: true,
        s: 0.72,
        spec: mix(
          CROWD,
          face('laugh', { look: -0.2 }),
          { armR: 1.45, armL: 0.45, bendR: 18 },
        ),
      });
      break;
    }
    case 3: {
      // S3 Stress Test: Rival's textbook approach fails — Rival panics clear of pink wake!
      out.push({
        id: id('pip'),
        pos: [TUNNEL_POS[0] - 0.96, 0, TUNNEL_POS[2] - 1.15],
        facing: 1,
        ground: true,
        s: 0.94,
        spec: mix(
          KIGGY,
          beats(t, [
            [0, 'intent', { look: 0.65 }],
            [T.giant, 'deadpan', { look: 0.72, brow: -0.25 }],
          ]),
          { armR: 0.62, bendR: 35, armL: 0.3, lean: 0.06 },
          life(t, 0.9),
        ),
      });
      out.push({
        id: id('rival'),
        pos: [TUNNEL_POS[0] + 1.32, 0, TUNNEL_POS[2] - 1.98],
        facing: -1,
        ground: true,
        s: 0.88,
        spec: mix(
          RIVAL,
          beats(t, [
            [0, 'smug', { look: -0.45 }],
            [T.giant, 'shock', { look: -0.5, sweat: true }],
          ]),
          { armL: 0.92, armR: 0.85, bendL: 34, bendR: 34 },
        ),
      });
      break;
    }
    case 4: {
      // S4 Mechanism Reveal: Authority shocked clear of airflow ribbons!
      const leanIn = act(t, T.trap + 0.35, 0.28, 0.18);
      out.push({
        id: id('pip'),
        pos: [TUNNEL_POS[0] - 0.94, 0, TUNNEL_POS[2] - 1.15],
        facing: 1,
        ground: true,
        s: 0.94,
        spec: mix(
          KIGGY,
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
      out.push({
        id: id('auth'),
        pos: [TUNNEL_POS[0] + 1.28, 0, TUNNEL_POS[2] - 1.98],
        facing: -1,
        ground: true,
        s: 0.88,
        spec: mix(
          AUTH,
          beats(t, [
            [0, 'puzzled', { look: -0.5 }],
            [T.trap, 'shock', { look: -0.55 }],
          ]),
          { armL: 0.62, bendL: 30, armR: 0.32 },
        ),
      });
      break;
    }
    case 5: {
      // S5 Closer + Payoff: Authority smiling on right, Rival fully inside left edge, Kiggy grins beside shelf
      const point = act(t, T.longer, 0.28, 0.16);
      out.push({
        id: id('pip'),
        pos: [SHOP_POS[0] - 0.38, 0, SHOP_POS[2] - 1.08],
        facing: 1,
        ground: true,
        s: 0.94,
        spec: mix(
          KIGGY,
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
      out.push({
        id: id('auth'),
        pos: [SHOP_POS[0] + 1.34, 0, SHOP_POS[2] - 1.22],
        facing: -1,
        ground: true,
        s: 0.84,
        spec: mix(
          AUTH,
          face('grin', { look: -0.45 }),
          { armL: 0.82, bendL: 28, armR: 0.35 },
        ),
      });
      out.push({
        id: id('rival'),
        pos: [SHOP_POS[0] - 0.96, 0, SHOP_POS[2] - 1.56],
        facing: 1,
        ground: true,
        s: 0.78,
        spec: mix(
          RIVAL,
          face('deadpan', { look: 0.45, sweat: true }),
          { armL: 0.2, armR: 0.2, headRot: 0.14, headDY: 4 },
        ),
      });
      break;
    }
  }

  // Let the generated shot-by-shot animation brief add a deterministic acting accent
  // on top of the hand-authored performance. The same frame always yields the same pose.
  const authoredBeats = getShotAnimation(t)?.beats ?? [];
  if (authoredBeats.length > 0) {
    const shotStart = cutOf(n);
    const shotEnd = cutOf(n + 1);
    const shotDuration = Math.max(0.1, shotEnd - shotStart);
    const shotProgress = clamp((t - shotStart) / shotDuration);
    const beatIndex = Math.min(authoredBeats.length - 1, Math.floor(shotProgress * authoredBeats.length));
    const beat = authoredBeats[beatIndex];
    const beatStart = shotStart + (beatIndex / authoredBeats.length) * shotDuration;
    const beatEnd = shotStart + ((beatIndex + 1) / authoredBeats.length) * shotDuration;
    const action = [beat.start_pose, beat.end_pose, beat.movement, beat.secondary_motion].filter(Boolean).join(' ').toLowerCase();
    const u = ease((t - beatStart) / Math.max(0.1, beatEnd - beatStart));
    const pulse = Math.sin(Math.PI * u);
    for (const actor of out) {
      const spec = { ...actor.spec };
      const isKiggy = actor.id.startsWith('pip');
      const isRival = actor.id.startsWith('rival');
      const isAuthority = actor.id.startsWith('auth');
      if (isKiggy && /recoil|flinch|stumble|shock|jolt/.test(action)) {
        spec.lean = (spec.lean ?? 0) - 0.18 * pulse;
        spec.armL = lerp(spec.armL ?? 0.3, 1.02, pulse * 0.72);
        spec.armR = lerp(spec.armR ?? 0.3, 1.08, pulse * 0.72);
        spec.bendL = lerp(spec.bendL ?? 20, 46, pulse * 0.65);
        spec.bendR = lerp(spec.bendR ?? 20, 48, pulse * 0.65);
      }
      if (isKiggy && /point|gesture|reveal|show|expose|present/.test(action)) {
        spec.armR = lerp(spec.armR ?? 0.35, 1.34, pulse);
        spec.bendR = lerp(spec.bendR ?? 24, 18, pulse);
        spec.look = lerp(spec.look ?? 0, 0.55, pulse);
      }
      if (isKiggy && /push|pull|lift|open|close|turn|carry|grip/.test(action)) {
        spec.lean = lerp(spec.lean ?? 0, 0.16, pulse);
        spec.armL = lerp(spec.armL ?? 0.3, 0.88, pulse);
        spec.armR = lerp(spec.armR ?? 0.3, 1.12, pulse);
      }
      if (isKiggy && /jump|leap|hop/.test(action)) {
        spec.bodyY = (spec.bodyY ?? 0) + 5 * pulse;
        spec.legL = lerp(spec.legL ?? 0, -0.28, pulse);
        spec.legR = lerp(spec.legR ?? 0, 0.28, pulse);
      }
      if (isRival && /panic|recoil|fail|collapse|bend|slip|break/.test(action)) {
        spec.lean = (spec.lean ?? 0) - 0.16 * pulse;
        spec.armL = lerp(spec.armL ?? 0.35, 1.12, pulse);
        spec.armR = lerp(spec.armR ?? 0.35, 1.02, pulse);
      }
      if (isAuthority && /shock|gasp|surprise|react|stunned/.test(action)) {
        spec.eyes = pulse > 0.48 ? 'ring' : spec.eyes;
        spec.mouth = pulse > 0.48 ? 'o' : spec.mouth;
        spec.armL = lerp(spec.armL ?? 0.3, 0.92, pulse);
      }
      actor.spec = spec;
    }
  }
  const input = typeof getInputProps === 'function' ? (getInputProps() as { npcCast?: NpcInput[] }) : {};
  const scriptedCharacters = getShotAssetSpecifications(t)?.characters ?? [];
  const describedNpcCount = scriptedCharacters.filter((character) =>
    !/kiggy|hero|main character/i.test(character.name_or_role || ''),
  ).length;
  const npcCount = Math.min(3, Math.max(input.npcCast?.length ?? 0, describedNpcCount));
  const npcRoles = ['auth', 'rival', 'crowd'];
  return out.filter((actor) =>
    actor.id.startsWith('pip') || npcRoles.slice(0, npcCount).some((role) => actor.id.startsWith(role)),
  );
}
