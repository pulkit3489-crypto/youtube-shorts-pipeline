// Procedural 3D Hero Props, Trophy Shelf Models, & Dynamic Stress-Test FX
// Every episode topic gets its own unmistakable 3D hero asset (before/rival vs Kiggy's fix),
// plus smart generic fallbacks for brand-new AI-generated scripts.
import React, { useMemo } from 'react';
import * as THREE from 'three';
import { clamp } from './cues';
import { ct, surfaceTex } from './tex2';

export type HeroPropId =
  | 'dented_golf_ball'
  | 'wooden_f1_plank'
  | 'heavy_anchor_chain'
  | 'round_plane_window'
  | 'tuned_mass_damper'
  | 'brass_pocket_watch'
  | 'rumble_strip_block'
  | 'aircraft_wing_rib'
  | 'striped_lighthouse_model'
  | 'stone_stair_wedge'
  | 'earth_pin_plug'
  | 'ship_bulbous_bow'
  | 'train_coned_wheel'
  | 'bridge_expansion_comb'
  | 'wavy_brick_wall'
  | 'generic_beam'
  | 'generic_wheel'
  | 'generic_tower'
  | 'car_crumple_zone'
  | 'reinforced_frame'
  | 'energy_absorber';

export type GroundStyle = 'fairway' | 'asphalt' | 'dock' | 'runway' | 'plaza' | 'cobble' | 'street';
export type StressFx = 'airflow' | 'load' | 'wave' | 'electric' | 'vibration' | 'visibility';

export type SceneAssets = {
  heroProp?: HeroPropId;
  previousProp?: HeroPropId | null;
  nextProp?: HeroPropId | null;
  groundStyle?: GroundStyle;
  stressFx?: StressFx;
  kiggyTool?: string;
};

export const HERO_PROP_IDS = new Set<HeroPropId>([
  'dented_golf_ball',
  'wooden_f1_plank',
  'heavy_anchor_chain',
  'round_plane_window',
  'tuned_mass_damper',
  'brass_pocket_watch',
  'rumble_strip_block',
  'aircraft_wing_rib',
  'striped_lighthouse_model',
  'stone_stair_wedge',
  'earth_pin_plug',
  'ship_bulbous_bow',
  'train_coned_wheel',
  'bridge_expansion_comb',
  'wavy_brick_wall',
  'generic_beam',
  'generic_wheel',
  'generic_tower',
  'car_crumple_zone',
  'reinforced_frame',
  'energy_absorber',
]);

const PROP_ALIASES: Record<string, HeroPropId> = {
  lighthouse_spiral_paint: 'striped_lighthouse_model',
  spiral_stair_step: 'stone_stair_wedge',
};

export const normalizePropId = (raw?: string | null, fallback: HeroPropId = 'dented_golf_ball'): HeroPropId => {
  const cleaned = (raw || '').trim().toLowerCase();
  const k = (PROP_ALIASES[cleaned] || cleaned) as HeroPropId;
  return HERO_PROP_IDS.has(k) ? k : fallback;
};


// Resolve a hero model from the spoken script instead of relying on a fixed
// per-episode prop. Specific phrases are checked before broad physical terms.
export const resolveHeroPropFromDialogue = (
  dialogue?: string | null,
  fallback: HeroPropId = 'generic_beam',
): HeroPropId => {
  const text = (dialogue || '')
    .toLowerCase()
    .replace(/[’']/g, '')
    .replace(/[^a-z0-9]+/g, ' ')
    .trim();
  if (!text) return fallback;

  const rules: Array<[RegExp, HeroPropId]> = [
    [/\bcrumple zone\b|\bsoft front\b|\bdeformation\b|\bcrushing\b|\bcollision\b/, 'car_crumple_zone'],
    [/\bshock absorption\b|\benergy dissipation\b|\bkinetic energy\b|\bbuffer\b/, 'energy_absorber'],
    [/\breinforced frame\b|\bsteel beam\b|\bimpact resistance\b|\bbending\b|\brigid\b/, 'reinforced_frame'],
  ];
  return rules.find(([pattern]) => pattern.test(text))?.[1] ?? fallback;
};

// ---------------------------------------------------------------- shared procedural textures
export const dimpleTex = () => ct('golfDimples', 512, 256, (g) => {
  g.fillStyle = '#F7F5F0';
  g.fillRect(0, 0, 512, 256);
  for (let y = 16; y < 256; y += 22) {
    const off = ((y / 22) | 0) % 2 === 0 ? 0 : 11;
    for (let x = off; x < 512; x += 22) {
      const gr = g.createRadialGradient(x - 1, y - 1, 1, x, y, 8.5);
      gr.addColorStop(0, '#B9C0CC');
      gr.addColorStop(0.65, '#E2E4EA');
      gr.addColorStop(1, '#FFFFFF');
      g.fillStyle = gr;
      g.beginPath();
      g.arc(x, y, 8.5, 0, Math.PI * 2);
      g.fill();
    }
  }
});

const brickTex = () => ct('terracottaBrick', 256, 256, (g, r) => {
  g.fillStyle = '#C9B9A6';
  g.fillRect(0, 0, 256, 256);
  for (let row = 0; row < 8; row++) {
    const off = row % 2 === 0 ? 0 : -24;
    for (let col = 0; col < 6; col++) {
      const shade = 0.85 + r() * 0.25;
      const cr = Math.min(255, Math.round(176 * shade));
      const cg = Math.min(255, Math.round(78 * shade));
      const cb = Math.min(255, Math.round(56 * shade));
      g.fillStyle = `rgb(${cr},${cg},${cb})`;
      g.fillRect(off + col * 52 + 2, row * 32 + 2, 48, 28);
    }
  }
}, { repeat: [2, 1] });

const watchFaceTex = () => ct('pocketWatchFace', 256, 256, (g) => {
  g.fillStyle = '#FBF5E4';
  g.fillRect(0, 0, 256, 256);
  g.strokeStyle = '#3B2C1A';
  g.lineWidth = 10;
  g.beginPath();
  g.arc(128, 128, 114, 0, Math.PI * 2);
  g.stroke();
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2;
    g.strokeStyle = '#2A2015';
    g.lineWidth = i % 3 === 0 ? 8 : 4;
    g.beginPath();
    g.moveTo(128 + Math.cos(a) * 86, 128 + Math.sin(a) * 86);
    g.lineTo(128 + Math.cos(a) * 102, 128 + Math.sin(a) * 102);
    g.stroke();
  }
  g.strokeStyle = '#1E1A16';
  g.lineWidth = 8;
  g.lineCap = 'round';
  g.beginPath();
  g.moveTo(128, 128);
  g.lineTo(128 + 42, 128 - 44);
  g.stroke();
  g.lineWidth = 5;
  g.beginPath();
  g.moveTo(128, 128);
  g.lineTo(128 - 18, 128 - 72);
  g.stroke();
  g.fillStyle = '#C9963B';
  g.beginPath();
  g.arc(128, 128, 10, 0, Math.PI * 2);
  g.fill();
});

const denimTex = () => ct('denimFabric', 256, 256, (g, r) => {
  g.fillStyle = '#2E4C78';
  g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 1200; i++) {
    g.fillStyle = i % 2 === 0 ? 'rgba(92,132,188,0.22)' : 'rgba(20,34,58,0.24)';
    g.fillRect(r() * 256, r() * 256, 6, 2);
  }
});

const woodPlankTex = () => ct('jabrocPlank', 256, 128, (g, r) => {
  g.fillStyle = '#C68846';
  g.fillRect(0, 0, 256, 128);
  for (let y = 0; y < 128; y += 3) {
    g.strokeStyle = r() < 0.5 ? 'rgba(84,48,18,0.28)' : 'rgba(240,198,136,0.2)';
    g.lineWidth = 2;
    g.beginPath();
    g.moveTo(0, y);
    g.bezierCurveTo(85, y + (r() - 0.5) * 4, 170, y + (r() - 0.5) * 4, 256, y);
    g.stroke();
  }
});

// ---------------------------------------------------------------- Hero Prop Renderer
// Centered horizontally around (0, 0, 0), sitting cleanly on local y = 0.
// Nominal stage size ~ 0.55m - 0.75m wide, 0.42m - 0.65m tall.
export const EpisodeProp: React.FC<{
  id?: HeroPropId;
  dialogue?: string;
  variant: 'rival' | 'fix';
  t?: number;
  scale?: number;
  mode?: 'stage' | 'lab' | 'trophy';
  accent?: string;
}> = ({ id: requestedId, dialogue, variant, t = 0, scale = 1, mode = 'stage', accent = '#FFB347' }) => {
  const id = resolveHeroPropFromDialogue(dialogue, requestedId ?? 'dented_golf_ball');
  const isFix = variant === 'fix';
  const dimples = useMemo(() => dimpleTex(), []);
  const brick = useMemo(() => brickTex(), []);
  const wFace = useMemo(() => watchFaceTex(), []);
  const denim = useMemo(() => denimTex(), []);
  const jabroc = useMemo(() => woodPlankTex(), []);
  const stoneSurface = useMemo(() => surfaceTex('stone'), []);
  const concreteSurface = useMemo(() => surfaceTex('concrete'), []);
  const metalSurface = useMemo(() => surfaceTex('metal'), []);
  const paintedSurface = useMemo(() => surfaceTex('paint'), []);
  const rubberSurface = useMemo(() => surfaceTex('rubber'), []);
  const glassSurface = useMemo(() => surfaceTex('glass'), []);
  const sway = Math.sin(t * 2.4);

  let body: React.ReactNode = null;

  switch (id) {
    case 'dented_golf_ball':
      body = (
        <group>
          {mode === 'stage' && (
            <mesh position={[0, 0.11, 0]} castShadow>
              <cylinderGeometry args={[0.025, 0.012, 0.22, 12]} />
              <meshStandardMaterial color="#E6CFA0" roughness={0.65} />
            </mesh>
          )}
          <mesh position={[0, mode === 'stage' ? 0.28 : 0.24, 0]} castShadow receiveShadow>
            <sphereGeometry args={[mode === 'lab' ? 0.24 : 0.16, 36, 28]} />
            <meshStandardMaterial
              color="#FAF8F3"
              map={isFix ? dimples : null}
              bumpMap={isFix ? dimples : null}
              bumpScale={isFix ? 0.036 : 0}
              roughness={isFix ? 0.34 : 0.16}
            />
          </mesh>
        </group>
      );
      break;

    case 'wooden_f1_plank':
      body = (
        <group rotation={[0, -0.25, 0]}>
          {/* Carbon fiber F1 chassis belly / wing section */}
          <mesh position={[0, 0.26, 0]} castShadow receiveShadow>
            <boxGeometry args={[0.84, 0.1, 0.36]} />
            <meshStandardMaterial color="#1E222B" roughness={0.32} metalness={0.55} />
          </mesh>
          {/* Red race sidepod strip */}
          <mesh position={[0, 0.34, 0]} castShadow>
            <boxGeometry args={[0.64, 0.09, 0.22]} />
            <meshStandardMaterial color="#C8342F" roughness={0.35} metalness={0.3} />
          </mesh>
          {/* Front wing endplates */}
          {[-0.41, 0.41].map((wx) => (
            <mesh key={wx} position={[wx, 0.25, 0]} castShadow>
              <boxGeometry args={[0.03, 0.18, 0.42]} />
              <meshStandardMaterial color="#D93B3B" roughness={0.4} />
            </mesh>
          ))}
          {/* Wheels hints with metallic rims */}
          {[-0.28, 0.28].map((wx) => (
            <group key={wx} position={[wx, 0.15, 0.2]} rotation={[Math.PI / 2, 0, 0]}>
              <mesh castShadow>
                <cylinderGeometry args={[0.13, 0.13, 0.1, 18]} />
                <meshStandardMaterial color="#1B1D22" roughness={0.9} />
              </mesh>
              <mesh>
                <cylinderGeometry args={[0.068, 0.068, 0.11, 14]} />
                <meshStandardMaterial color="#C8D0DC" roughness={0.3} metalness={0.78} />
              </mesh>
            </group>
          ))}
          {/* Skid plank: missing/scraping spark plate on rival vs Jabroc wood plank on fix */}
          {isFix ? (
            <group position={[0, 0.16, 0]}>
              <mesh castShadow receiveShadow>
                <boxGeometry args={[0.68, 0.065, 0.16]} />
                <meshStandardMaterial map={jabroc} color="#DF9D56" roughness={0.55} />
              </mesh>
              {[-0.24, 0, 0.24].map((bx) => (
                <mesh key={bx} position={[bx, -0.025, 0]}>
                  <boxGeometry args={[0.08, 0.025, 0.07]} />
                  <meshStandardMaterial color="#C6CED9" roughness={0.25} metalness={0.85} />
                </mesh>
              ))}
            </group>
          ) : (
            <group position={[0, 0.14, 0]}>
              <mesh rotation={[0, 0, -0.06]} castShadow>
                <boxGeometry args={[0.68, 0.03, 0.16]} />
                <meshStandardMaterial color="#3A3F4B" roughness={0.45} metalness={0.6} />
              </mesh>
              {/* Scrape sparks under unprotected low floor */}
              {mode !== 'trophy' && [-0.22, 0.0, 0.2].map((sx, i) => (
                <mesh key={sx} position={[sx, -0.05, (i % 2 === 0 ? 0.05 : -0.05)]} rotation={[0, 0, 0.4]}>
                  <boxGeometry args={[0.09, 0.02, 0.02]} />
                  <meshBasicMaterial color={i % 2 === 0 ? '#FF8B3D' : '#FFE066'} toneMapped={false} />
                </mesh>
              ))}
            </group>
          )}
        </group>
      );
      break;

    case 'heavy_anchor_chain':
      body = (
        <group>
          {/* Steel seabed anchor centered comfortably inside pedestal */}
          <group position={[0.16, 0.21, 0]} rotation={[0, 0, isFix ? 0.08 : -0.46]}>
            <mesh castShadow><boxGeometry args={[0.065, 0.42, 0.065]} /><meshStandardMaterial map={metalSurface} bumpMap={metalSurface} bumpScale={0.018} color="#AAB4C2" roughness={0.38} metalness={0.82} /></mesh>
            <mesh position={[0, 0.16, 0]} castShadow><boxGeometry args={[0.22, 0.045, 0.045]} /><meshStandardMaterial map={metalSurface} bumpMap={metalSurface} bumpScale={0.014} color="#AAB4C2" roughness={0.38} metalness={0.82} /></mesh>
            <mesh position={[0, -0.14, 0]} rotation={[0, 0, Math.PI]} castShadow><torusGeometry args={[0.13, 0.032, 8, 18, Math.PI]} /><meshStandardMaterial map={metalSurface} bumpMap={metalSurface} bumpScale={0.014} color="#8997A9" roughness={0.4} metalness={0.82} /></mesh>
          </group>
          {/* Fix: heavy interlocked sagging catenary chain lying low; Rival: thin taut steep cable */}
          {isFix
            ? [0, 1, 2, 3, 4, 5, 6].map((i) => {
                const u = i / 6;
                const x = -0.29 + u * 0.44;
                const y = 0.068 + Math.pow(Math.max(0, 0.45 - u), 1.6) * 0.34;
                return (
                  <mesh key={i} position={[x, y, 0]} rotation={[i % 2 === 0 ? 0 : Math.PI / 2, 0, 0.08]} castShadow>
                    <torusGeometry args={[0.052, 0.019, 8, 14]} />
                    <meshStandardMaterial color="#596270" roughness={0.48} metalness={0.78} />
                  </mesh>
                );
              })
            : (
                <mesh position={[-0.08, 0.34, 0]} rotation={[0, 0, -0.68]} castShadow>
                  <cylinderGeometry args={[0.015, 0.015, 0.64, 8]} />
                  <meshStandardMaterial color="#C86D52" roughness={0.45} metalness={0.5} />
                </mesh>
              )}
        </group>
      );
      break;

    case 'round_plane_window':
      body = (
        <group>
          {/* Curved aluminum fuselage wall frame */}
          <mesh position={[0, 0.32, 0]} castShadow receiveShadow>
            <boxGeometry args={[0.72, 0.56, 0.12]} />
            <meshStandardMaterial map={paintedSurface} bumpMap={paintedSurface} bumpScale={0.008} color="#DFE4EC" roughness={0.38} metalness={0.55} />
          </mesh>
          {/* Airline accent stripe */}
          <mesh position={[0, 0.12, 0.064]}>
            <boxGeometry args={[0.72, 0.07, 0.01]} />
            <meshStandardMaterial color="#255BA6" roughness={0.45} />
          </mesh>
          {isFix ? (
            /* Smooth rounded oval cabin window */
            <group position={[0, 0.36, 0.065]}>
              <mesh rotation={[Math.PI / 2, 0, 0]} scale={[0.85, 1, 1.18]}>
                <cylinderGeometry args={[0.17, 0.17, 0.04, 28]} />
                <meshStandardMaterial map={glassSurface} bumpMap={glassSurface} bumpScale={0.0015} color="#A9D8F0" roughness={0.12} metalness={0.18} />
              </mesh>
              <mesh position={[0, 0, 0.012]} rotation={[Math.PI / 2, 0, 0]} scale={[0.76, 1, 1.08]}>
                <cylinderGeometry args={[0.15, 0.15, 0.03, 28]} />
                <meshStandardMaterial map={glassSurface} color="#75D2FF" roughness={0.08} metalness={0.12} transparent opacity={0.78} />
              </mesh>
            </group>
          ) : (
            /* Dangerous sharp square window with glowing red corner stress cracks */
            <group position={[0, 0.36, 0.065]}>
              <mesh>
                <boxGeometry args={[0.3, 0.34, 0.04]} />
                <meshStandardMaterial map={glassSurface} bumpMap={glassSurface} bumpScale={0.001} color="#6D9AB8" roughness={0.14} metalness={0.22} />
              </mesh>
              <mesh position={[0, 0, 0.022]}>
                <planeGeometry args={[0.24, 0.28]} />
                <meshStandardMaterial map={glassSurface} color="#4A89B8" roughness={0.1} metalness={0.18} transparent opacity={0.82} />
              </mesh>
              {[[-0.15, 0.17, -0.7], [0.15, 0.17, 0.7], [-0.15, -0.17, 0.7], [0.15, -0.17, -0.7]].map(([cx, cy, rz], i) => (
                <mesh key={i} position={[cx * 1.12, cy * 1.12, 0.026]} rotation={[0, 0, rz]}>
                  <boxGeometry args={[0.14, 0.024, 0.01]} />
                  <meshBasicMaterial color="#FF4B5C" toneMapped={false} />
                </mesh>
              ))}
            </group>
          )}
        </group>
      );
      break;

    case 'tuned_mass_damper': {
      const towerTilt = isFix ? sway * 0.025 : sway * 0.16;
      const ballSwing = isFix ? -sway * 0.22 : 0;
      body = (
        <group>
          {/* Base foundation slab */}
          <mesh position={[0, 0.04, 0]} castShadow receiveShadow>
            <boxGeometry args={[0.62, 0.08, 0.42]} />
            <meshStandardMaterial color="#40495C" roughness={0.7} />
          </mesh>
          {/* Glass/steel skyscraper cutaway frame */}
          <group position={[0, 0.08, 0]} rotation={[0, 0, towerTilt]}>
            {[-0.2, 0.2].map((px) => (
              <mesh key={px} position={[px, 0.32, 0]} castShadow>
                <boxGeometry args={[0.055, 0.64, 0.22]} />
                <meshStandardMaterial map={metalSurface} bumpMap={metalSurface} bumpScale={0.01} color="#7894B8" roughness={0.34} metalness={0.62} />
              </mesh>
            ))}
            <mesh position={[0, 0.64, 0]} castShadow>
              <boxGeometry args={[0.48, 0.06, 0.24]} />
              <meshStandardMaterial color="#3E4E68" roughness={0.4} metalness={0.6} />
            </mesh>
            <mesh position={[0, 0.72, 0]} castShadow>
              <cylinderGeometry args={[0.015, 0.035, 0.14, 8]} />
              <meshStandardMaterial color="#9BA8BD" roughness={0.3} metalness={0.8} />
            </mesh>
            {isFix ? (
              /* Giant golden suspended tuned mass damper pendulum */
              <group position={[0, 0.6, 0]} rotation={[0, 0, ballSwing]}>
                <mesh position={[-0.08, -0.15, 0]} rotation={[0, 0, -0.22]}>
                  <cylinderGeometry args={[0.012, 0.012, 0.32, 8]} />
                  <meshStandardMaterial color="#C8CFD8" metalness={0.8} roughness={0.3} />
                </mesh>
                <mesh position={[0.08, -0.15, 0]} rotation={[0, 0, 0.22]}>
                  <cylinderGeometry args={[0.012, 0.012, 0.32, 8]} />
                  <meshStandardMaterial color="#C8CFD8" metalness={0.8} roughness={0.3} />
                </mesh>
                <mesh position={[0, -0.32, 0]} castShadow>
                  <sphereGeometry args={[0.135, 28, 22]} />
                  <meshStandardMaterial color="#E6B645" roughness={0.26} metalness={0.82} />
                </mesh>
              </group>
            ) : (
              /* Hollow empty skyscraper core swaying dangerously */
              <mesh position={[0, 0.32, 0]}>
                <boxGeometry args={[0.32, 0.56, 0.08]} />
                <meshStandardMaterial map={glassSurface} color="#9EC7F0" transparent opacity={0.42} roughness={0.12} metalness={0.12} />
              </mesh>
            )}
          </group>
        </group>
      );
      break;
    }

    case 'brass_pocket_watch':
      body = (
        <group>
          {/* Denim jeans backing + tiny riveted pocket */}
          <mesh position={[0, 0.26, -0.06]} castShadow receiveShadow>
            <boxGeometry args={[0.66, 0.52, 0.1]} />
            <meshStandardMaterial map={denim} roughness={0.88} />
          </mesh>
          {/* Contrast stitch front pocket */}
          <mesh position={[0, 0.2, 0.02]} castShadow>
            <boxGeometry args={[0.42, 0.26, 0.05]} />
            <meshStandardMaterial map={denim} color="#28436A" roughness={0.9} />
          </mesh>
          {/* Copper corner rivets */}
          {[-0.19, 0.19].map((rx) => (
            <mesh key={rx} position={[rx, 0.32, 0.052]} rotation={[Math.PI / 2, 0, 0]}>
              <cylinderGeometry args={[0.02, 0.02, 0.02, 10]} />
              <meshStandardMaterial color="#C87544" roughness={0.35} metalness={0.8} />
            </mesh>
          ))}
          {isFix ? (
            /* Brass pocket watch snug inside the watch pocket */
            <group position={[0, 0.39, 0.05]}>
              <mesh rotation={[Math.PI / 2, 0, 0]} castShadow>
                <cylinderGeometry args={[0.14, 0.14, 0.055, 28]} />
                <meshStandardMaterial color="#D9A841" roughness={0.28} metalness={0.82} />
              </mesh>
              <mesh position={[0, 0, 0.03]} rotation={[Math.PI / 2, 0, 0]}>
                <cylinderGeometry args={[0.115, 0.115, 0.012, 28]} />
                <meshBasicMaterial map={wFace} />
              </mesh>
              <mesh position={[0, 0.16, 0]}><torusGeometry args={[0.04, 0.012, 8, 16]} /><meshStandardMaterial color="#D9A841" metalness={0.85} roughness={0.25} /></mesh>
            </group>
          ) : (
            /* Cracked oversized phone/watch sliding out */
            <group position={[0.04, 0.44, 0.06]} rotation={[0, 0, -0.26]}>
              <mesh rotation={[Math.PI / 2, 0, 0]} castShadow>
                <cylinderGeometry args={[0.135, 0.135, 0.045, 24]} />
                <meshStandardMaterial color="#9A8968" roughness={0.5} metalness={0.6} />
              </mesh>
              <mesh position={[0, 0, 0.026]} rotation={[0, 0, 0.6]}>
                <boxGeometry args={[0.2, 0.018, 0.01]} />
                <meshBasicMaterial color="#FF5050" toneMapped={false} />
              </mesh>
            </group>
          )}
        </group>
      );
      break;

    case 'rumble_strip_block':
      body = (
        <group rotation={[0, -0.25, 0]}>
          {/* Asphalt road slab */}
          <mesh position={[0, 0.08, 0]} castShadow receiveShadow>
            <boxGeometry args={[0.84, 0.16, 0.48]} />
            <meshStandardMaterial color="#343840" roughness={0.9} />
          </mesh>
          {/* Yellow shoulder edge stripe */}
          <mesh position={[0, 0.165, -0.17]}>
            <boxGeometry args={[0.84, 0.012, 0.055]} />
            <meshStandardMaterial color="#E6B83A" roughness={0.6} />
          </mesh>
          {/* Grooved rumble strips on fix vs plain smooth dangerous shoulder on rival */}
          {isFix && [-0.3, -0.18, -0.06, 0.06, 0.18, 0.3].map((gx) => (
            <mesh key={gx} position={[gx, 0.168, 0.02]}>
              <boxGeometry args={[0.07, 0.022, 0.24]} />
              <meshStandardMaterial color="#1F2228" roughness={0.95} />
            </mesh>
          ))}
          {/* Rubber tire rolling onto the shoulder */}
          <group position={[isFix ? 0.06 * Math.sin(t * 9) : 0.1, 0.3 + (isFix ? Math.abs(Math.sin(t * 22)) * 0.028 : 0), 0.04]} rotation={[Math.PI / 2, 0, 0]}>
            <mesh castShadow>
              <cylinderGeometry args={[0.16, 0.16, 0.14, 22]} />
              <meshStandardMaterial map={rubberSurface} bumpMap={rubberSurface} bumpScale={0.025} color="#34383D" roughness={0.96} />
            </mesh>
            <mesh>
              <cylinderGeometry args={[0.085, 0.085, 0.15, 16]} />
              <meshStandardMaterial color="#B5BCC8" roughness={0.35} metalness={0.7} />
            </mesh>
          </group>
        </group>
      );
      break;

    case 'aircraft_wing_rib':
      body = (
        <group>
          {/* Tapered wing structural aluminum rib */}
          <mesh position={[0, 0.32, 0]} castShadow receiveShadow>
            <boxGeometry args={[0.82, 0.32, 0.09]} />
            <meshStandardMaterial map={metalSurface} bumpMap={metalSurface} bumpScale={0.01} color="#CFD6E0" roughness={0.3} metalness={0.78} />
          </mesh>
          <mesh position={[0, 0.49, 0]} castShadow>
            <boxGeometry args={[0.84, 0.04, 0.13]} />
            <meshStandardMaterial map={metalSurface} bumpMap={metalSurface} bumpScale={0.008} color="#9BA6B8" roughness={0.3} metalness={0.82} />
          </mesh>
          <mesh position={[0, 0.15, 0]} castShadow>
            <boxGeometry args={[0.84, 0.04, 0.13]} />
            <meshStandardMaterial map={metalSurface} bumpMap={metalSurface} bumpScale={0.008} color="#9BA6B8" roughness={0.3} metalness={0.82} />
          </mesh>
          {isFix ? (
            /* Flanged lightening holes punched cleanly through the rib */
            [-0.24, 0, 0.24].map((hx, i) => (
              <group key={hx} position={[hx, 0.32, 0]}>
                <mesh rotation={[Math.PI / 2, 0, 0]}>
                  <cylinderGeometry args={[0.088 - i * 0.008, 0.088 - i * 0.008, 0.11, 20]} />
                  <meshStandardMaterial color="#182132" roughness={0.9} />
                </mesh>
                <mesh position={[0, 0, 0.052]}>
                  <torusGeometry args={[0.088 - i * 0.008, 0.016, 8, 22]} />
                  <meshStandardMaterial color="#E6EBF2" roughness={0.28} metalness={0.82} />
                </mesh>
              </group>
            ))
          ) : (
            /* Heavy solid slab bending/sagging badge */
            <mesh position={[0, 0.32, 0.05]}>
              <boxGeometry args={[0.62, 0.12, 0.02]} />
              <meshStandardMaterial color="#8A3E3E" roughness={0.55} />
            </mesh>
          )}
        </group>
      );
      break;

    case 'striped_lighthouse_model':
      body = (
        <group>
          {/* Rocky coastal plinth */}
          <mesh position={[0, 0.06, 0]} castShadow receiveShadow>
            <cylinderGeometry args={[0.28, 0.34, 0.12, 12]} />
            <meshStandardMaterial map={stoneSurface} bumpMap={stoneSurface} bumpScale={0.055} color="#8B877F" roughness={0.94} />
          </mesh>
          {/* Stacked tapered lighthouse bands: bold red/white daymark stripes on fix vs plain gray on rival */}
          {[0, 1, 2, 3].map((i) => (
            <mesh key={i} position={[0, 0.18 + i * 0.12, 0]} castShadow>
              <cylinderGeometry args={[0.145 - i * 0.018, 0.165 - i * 0.018, 0.122, 16]} />
              <meshStandardMaterial
                color={isFix ? (i % 2 === 0 ? '#F4F1EA' : '#D13B34') : '#8C9199'}
                roughness={0.7}
              />
            </mesh>
          ))}
          {/* Lantern room & roof */}
          <mesh position={[0, 0.64, 0]}>
            <cylinderGeometry args={[0.09, 0.09, 0.1, 14]} />
            <meshBasicMaterial color="#FFF3A8" toneMapped={false} />
          </mesh>
          <mesh position={[0, 0.72, 0]} castShadow>
            <coneGeometry args={[0.12, 0.12, 14]} />
            <meshStandardMaterial color="#252C38" roughness={0.55} />
          </mesh>
        </group>
      );
      break;

    case 'stone_stair_wedge':
      body = (
        <group rotation={[0, isFix ? 0.3 : -0.3, 0]}>
          {/* Central stone newel column */}
          <mesh position={[0, 0.34, 0]} castShadow>
            <cylinderGeometry args={[0.08, 0.08, 0.68, 12]} />
            <meshStandardMaterial map={stoneSurface} bumpMap={stoneSurface} bumpScale={0.06} color="#8A857A" roughness={0.96} />
          </mesh>
          {/* Ascending spiral wedge steps (clockwise on fix vs reverse on rival) */}
          {[0, 1, 2, 3, 4, 5, 6].map((i) => {
            const ang = (isFix ? -1 : 1) * i * 0.62;
            const y = 0.06 + i * 0.085;
            return (
              <group key={i} position={[0, y, 0]} rotation={[0, ang, 0]}>
                <mesh position={[0.18, 0, 0]} castShadow receiveShadow>
                  <boxGeometry args={[0.26, 0.055, 0.14]} />
                  <meshStandardMaterial map={stoneSurface} bumpMap={stoneSurface} bumpScale={0.045} color={i % 2 === 0 ? '#B3AA9A' : '#948C80'} roughness={0.94} />
                </mesh>
              </group>
            );
          })}
          {/* Battlement cap hint */}
          <mesh position={[0, 0.68, 0]}>
            <cylinderGeometry args={[0.11, 0.095, 0.06, 12]} />
            <meshStandardMaterial color={isFix ? '#C99B3B' : '#6A655D'} roughness={0.55} />
          </mesh>
        </group>
      );
      break;

    case 'earth_pin_plug':
      body = (
        <group rotation={[0, -0.35, 0]}>
          {/* Molded plug body */}
          <mesh position={[-0.14, 0.28, 0]} castShadow receiveShadow>
            <boxGeometry args={[0.32, 0.36, 0.26]} />
            <meshStandardMaterial color="#2C3038" roughness={0.5} />
          </mesh>
          {/* Cord tail */}
          <mesh position={[-0.36, 0.22, 0]} rotation={[0, 0, Math.PI / 2]}>
            <cylinderGeometry args={[0.04, 0.04, 0.2, 10]} />
            <meshStandardMaterial color="#1B1D22" roughness={0.7} />
          </mesh>
          {/* Live & Neutral bottom prongs (short) */}
          {[-0.075, 0.075].map((pz) => (
            <mesh key={pz} position={[0.12, 0.21, pz]} castShadow>
              <boxGeometry args={[0.22, 0.045, 0.04]} />
              <meshStandardMaterial color="#D4A642" roughness={0.28} metalness={0.85} />
            </mesh>
          ))}
          {/* Top Earth/Ground prong: noticeably LONGER on fix vs short/missing on rival */}
          {isFix ? (
            <mesh position={[0.19, 0.36, 0]} castShadow>
              <boxGeometry args={[0.36, 0.055, 0.048]} />
              <meshStandardMaterial color="#F2C85B" roughness={0.22} metalness={0.88} />
            </mesh>
          ) : (
            <mesh position={[0.1, 0.36, 0]} castShadow>
              <boxGeometry args={[0.18, 0.05, 0.045]} />
              <meshStandardMaterial color="#9E4A4A" roughness={0.45} metalness={0.6} />
            </mesh>
          )}
        </group>
      );
      break;

    case 'ship_bulbous_bow':
      body = (
        <group>
          {/* Water strip */}
          <mesh position={[0, 0.06, 0]} receiveShadow>
            <boxGeometry args={[0.88, 0.12, 0.42]} />
            <meshStandardMaterial color="#1E6684" roughness={0.25} metalness={0.2} />
          </mesh>
          {/* Cargo ship upper hull */}
          <mesh position={[-0.06, 0.34, 0]} castShadow>
            <boxGeometry args={[0.62, 0.3, 0.24]} />
            <meshStandardMaterial map={paintedSurface} bumpMap={paintedSurface} bumpScale={0.008} color="#2C384B" roughness={0.52} metalness={0.25} />
          </mesh>
          {/* Red lower anti-fouling hull */}
          <mesh position={[-0.04, 0.16, 0]} castShadow>
            <boxGeometry args={[0.64, 0.16, 0.25]} />
            <meshStandardMaterial map={paintedSurface} bumpMap={paintedSurface} bumpScale={0.012} color="#A63434" roughness={0.58} metalness={0.18} />
          </mesh>
          {/* Tapered prow */}
          <mesh position={[0.28, 0.3, 0]} rotation={[0, 0, -0.35]} castShadow>
            <boxGeometry args={[0.18, 0.34, 0.14]} />
            <meshStandardMaterial map={paintedSurface} bumpMap={paintedSurface} bumpScale={0.008} color="#2C384B" roughness={0.52} metalness={0.25} />
          </mesh>
          {/* Fix: protruding underwater bulbous potato nose */}
          {isFix && (
            <mesh position={[0.38, 0.14, 0]} scale={[1.45, 0.85, 0.8]} castShadow>
              <sphereGeometry args={[0.1, 22, 16]} />
              <meshStandardMaterial color="#C83E3A" roughness={0.45} />
            </mesh>
          )}
        </group>
      );
      break;

    case 'train_coned_wheel':
      body = (
        <group rotation={[0, -0.35, 0]}>
          {/* Dual steel railroad rails */}
          {[-0.24, 0.24].map((rz) => (
            <mesh key={rz} position={[0, 0.04, rz]} castShadow receiveShadow>
              <boxGeometry args={[0.76, 0.08, 0.055]} />
              <meshStandardMaterial map={metalSurface} bumpMap={metalSurface} bumpScale={0.01} color="#9BA5B3" roughness={0.34} metalness={0.84} />
            </mesh>
          ))}
          {/* Solid axle */}
          <mesh position={[0, 0.25, 0]} rotation={[Math.PI / 2, 0, 0]} castShadow>
            <cylinderGeometry args={[0.038, 0.038, 0.56, 14]} />
            <meshStandardMaterial color="#3A404D" roughness={0.35} metalness={0.8} />
          </mesh>
          {/* Left & Right steel wheels: noticeably tapered cones on fix vs flat cylinders on rival */}
          {[-0.24, 0.24].map((rz) => (
            <mesh key={rz} position={[0, 0.25, rz]} rotation={[rz > 0 ? -Math.PI / 2 : Math.PI / 2, 0, 0]} castShadow>
              <cylinderGeometry args={[isFix ? 0.145 : 0.17, isFix ? 0.185 : 0.17, 0.095, 24]} />
              <meshStandardMaterial color={isFix ? '#C6CEDB' : '#7E6464'} roughness={0.32} metalness={0.82} />
            </mesh>
          ))}
        </group>
      );
      break;

    case 'bridge_expansion_comb':
      body = (
        <group>
          {/* Two road deck halves */}
          <mesh position={[-0.26, 0.2, 0]} castShadow receiveShadow>
            <boxGeometry args={[0.38, 0.16, 0.42]} />
            <meshStandardMaterial map={concreteSurface} bumpMap={concreteSurface} bumpScale={0.035} color="#89919D" roughness={0.92} />
          </mesh>
          <mesh position={[0.26, 0.2, 0]} castShadow receiveShadow>
            <boxGeometry args={[0.38, 0.16, 0.42]} />
            <meshStandardMaterial map={concreteSurface} bumpMap={concreteSurface} bumpScale={0.035} color="#89919D" roughness={0.92} />
          </mesh>
          {/* Concrete support piers */}
          {[-0.3, 0.3].map((px) => (
            <mesh key={px} position={[px, 0.07, 0]} castShadow>
              <boxGeometry args={[0.16, 0.14, 0.34]} />
              <meshStandardMaterial map={concreteSurface} bumpMap={concreteSurface} bumpScale={0.045} color="#A1A7AE" roughness={0.95} />
            </mesh>
          ))}
          {isFix ? (
            /* Interlocking steel finger expansion comb bridging the thermal gap */
            <group position={[0, 0.285, 0]}>
              {[-0.14, -0.05, 0.04, 0.13].map((tz, i) => (
                <mesh key={tz} position={[i % 2 === 0 ? -0.03 : 0.03, 0, tz]} castShadow>
                  <boxGeometry args={[0.14, 0.03, 0.04]} />
                  <meshStandardMaterial color="#C8D0DC" roughness={0.3} metalness={0.82} />
                </mesh>
              ))}
            </group>
          ) : (
            /* Buckled cracked solid road slab pushed up by thermal expansion */
            <group position={[0, 0.31, 0]}>
              <mesh position={[-0.07, 0.02, 0]} rotation={[0, 0, 0.28]} castShadow>
                <boxGeometry args={[0.18, 0.09, 0.42]} />
                <meshStandardMaterial color="#8C4844" roughness={0.8} />
              </mesh>
              <mesh position={[0.07, 0.02, 0]} rotation={[0, 0, -0.28]} castShadow>
                <boxGeometry args={[0.18, 0.09, 0.42]} />
                <meshStandardMaterial color="#8C4844" roughness={0.8} />
              </mesh>
            </group>
          )}
        </group>
      );
      break;

    case 'wavy_brick_wall':
      body = (
        <group>
          {isFix ? (
            /* Serpentine single-brick-thick crinkle-crankle wall */
            [-0.3, -0.18, -0.06, 0.06, 0.18, 0.3].map((wx, i) => (
              <mesh key={wx} position={[wx, 0.24, Math.sin(i * 1.15) * 0.11]} rotation={[0, Math.cos(i * 1.15) * 0.48, 0]} castShadow receiveShadow>
                <boxGeometry args={[0.16, 0.46, 0.075]} />
                <meshStandardMaterial map={brick} roughness={0.88} />
              </mesh>
            ))
          ) : (
            /* Straight thin brick wall tipping over */
            <group position={[0, 0.02, 0]} rotation={[0.32, 0, 0]}>
              <mesh position={[0, 0.23, 0]} castShadow receiveShadow>
                <boxGeometry args={[0.72, 0.46, 0.08]} />
                <meshStandardMaterial map={brick} color="#9E7872" roughness={0.9} />
              </mesh>
            </group>
          )}
        </group>
      );
      break;

    case 'car_crumple_zone':
      body = (
        <group>
          {/* Longitudinal rails and a deliberately collapsible accordion nose. */}
          {[-0.2, 0.2].map((x) => (
            <mesh key={x} position={[x, 0.2, -0.02]} castShadow>
              <boxGeometry args={[0.065, 0.3, 0.62]} />
              <meshStandardMaterial color={isFix ? '#64758B' : '#8A5252'} metalness={0.62} roughness={0.42} />
            </mesh>
          ))}
          <mesh position={[0, 0.36, -0.02]} castShadow>
            <boxGeometry args={[0.5, 0.07, 0.58]} />
            <meshStandardMaterial color="#303A49" metalness={0.55} roughness={0.48} />
          </mesh>
          {Array.from({ length: 5 }, (_, i) => {
            const z = 0.18 - i * 0.105;
            const compression = isFix ? 1 : 0.58 + 0.08 * Math.sin(t * 4 + i);
            return (
              <mesh key={i} position={[0, 0.2, z]} rotation={[0, 0, isFix ? 0 : (i % 2 === 0 ? 0.12 : -0.12)]} castShadow>
                <boxGeometry args={[0.34 * compression, 0.075, 0.045]} />
                <meshStandardMaterial color={isFix ? '#E6A34A' : '#C65B50'} metalness={0.42} roughness={0.52} />
              </mesh>
            );
          })}
          <mesh position={[0, 0.2, 0.34]} castShadow>
            <boxGeometry args={[0.48, 0.18, 0.07]} />
            <meshStandardMaterial color={isFix ? '#F0B65B' : '#A94747'} metalness={0.28} roughness={0.5} />
          </mesh>
        </group>
      );
      break;

    case 'reinforced_frame':
      body = (
        <group>
          {/* A readable miniature ladder-frame chassis with cross-members. */}
          {[-0.2, 0.2].map((x) => (
            <mesh key={x} position={[x, 0.19, 0]} castShadow>
              <boxGeometry args={[0.075, 0.12, 0.72]} />
              <meshStandardMaterial color={isFix ? '#A8B8C9' : '#7C5960'} metalness={0.78} roughness={0.32} />
            </mesh>
          ))}
          {[-0.25, 0, 0.25].map((z) => (
            <mesh key={z} position={[0, 0.2, z]} castShadow>
              <boxGeometry args={[0.5, 0.095, 0.07]} />
              <meshStandardMaterial color={isFix ? '#D5A64D' : '#6D5660'} metalness={0.72} roughness={0.35} />
            </mesh>
          ))}
          {isFix ? [-0.16, 0.16].map((x) => (
            <mesh key={x} position={[x, 0.34, 0]} castShadow>
              <boxGeometry args={[0.045, 0.22, 0.62]} />
              <meshStandardMaterial color="#D6E0EA" metalness={0.82} roughness={0.28} />
            </mesh>
          )) : (
            <mesh position={[0, 0.31, 0]} rotation={[0, 0, 0.16]} castShadow>
              <boxGeometry args={[0.48, 0.06, 0.62]} />
              <meshStandardMaterial color="#9A5555" metalness={0.45} roughness={0.5} />
            </mesh>
          )}
        </group>
      );
      break;

    case 'energy_absorber':
      body = (
        <group>
          {/* Impact buffer: guided piston, compressible spring and end plates. */}
          <mesh position={[0, 0.12, 0]} castShadow>
            <boxGeometry args={[0.62, 0.08, 0.38]} />
            <meshStandardMaterial color="#3C4655" metalness={0.55} roughness={0.55} />
          </mesh>
          {[-0.18, 0.18].map((x) => (
            <group key={x} position={[x, 0.22, 0]}>
              <mesh position={[0, 0.16, 0]} castShadow>
                <cylinderGeometry args={[0.025, 0.025, 0.32, 12]} />
                <meshStandardMaterial color="#C6D0DC" metalness={0.85} roughness={0.28} />
              </mesh>
              <mesh position={[0, isFix ? 0.31 : 0.24, 0]} castShadow>
                <torusGeometry args={[isFix ? 0.09 : 0.055, 0.022, 10, 24]} />
                <meshStandardMaterial color={isFix ? '#E8B54E' : '#C65B50'} metalness={0.72} roughness={0.34} />
              </mesh>
              <mesh position={[0, isFix ? 0.4 : 0.32, 0]} castShadow>
                <boxGeometry args={[0.16, 0.045, 0.16]} />
                <meshStandardMaterial color="#8796A8" metalness={0.7} roughness={0.35} />
              </mesh>
            </group>
          ))}
        </group>
      );
      break;

    case 'generic_wheel':
      body = (
        <group rotation={[0, -0.25, 0]}>
          <mesh position={[0, 0.28, 0]} rotation={[Math.PI / 2, 0, 0]} castShadow>
            <torusGeometry args={[0.21, 0.055, 14, 28]} />
            <meshStandardMaterial color={isFix ? accent : '#5E6570'} roughness={0.35} metalness={0.6} />
          </mesh>
          <mesh position={[0, 0.28, 0]} rotation={[0, 0, sway * 0.25]}>
            <boxGeometry args={[0.38, 0.045, 0.045]} />
            <meshStandardMaterial color="#D4D9E2" metalness={0.75} roughness={0.3} />
          </mesh>
        </group>
      );
      break;

    case 'generic_tower':
      body = (
        <group>
          <mesh position={[0, 0.05, 0]} castShadow>
            <boxGeometry args={[0.52, 0.1, 0.42]} />
            <meshStandardMaterial color="#464E5C" roughness={0.75} />
          </mesh>
          <mesh position={[0, 0.34, 0]} rotation={[0, 0, isFix ? 0 : 0.14]} castShadow>
            <cylinderGeometry args={[0.12, 0.17, 0.52, 16]} />
            <meshStandardMaterial color={isFix ? accent : '#7A6D6D'} roughness={0.45} metalness={0.45} />
          </mesh>
          <mesh position={[0, 0.64, 0]} castShadow>
            <coneGeometry args={[0.14, 0.14, 16]} />
            <meshStandardMaterial color="#2C3442" roughness={0.5} />
          </mesh>
        </group>
      );
      break;

    case 'generic_beam':
    default:
      body = (
        <group>
          {[-0.24, 0.24].map((px) => (
            <mesh key={px} position={[px, 0.12, 0]} castShadow>
              <boxGeometry args={[0.1, 0.24, 0.2]} />
              <meshStandardMaterial color="#586170" roughness={0.75} />
            </mesh>
          ))}
          <mesh position={[0, 0.29, 0]} rotation={[0, 0, isFix ? 0 : -0.14]} castShadow>
            <boxGeometry args={[0.72, 0.12, 0.2]} />
            <meshStandardMaterial color={isFix ? accent : '#8A5252'} roughness={0.42} metalness={0.5} />
          </mesh>
          {isFix && [-0.18, 0, 0.18].map((rx) => (
            <mesh key={rx} position={[rx, 0.29, 0.105]} rotation={[Math.PI / 2, 0, 0]}>
              <cylinderGeometry args={[0.032, 0.032, 0.03, 12]} />
              <meshStandardMaterial color="#E6ECF5" metalness={0.8} roughness={0.25} />
            </mesh>
          ))}
        </group>
      );
      break;
  }

  // Small, physically motivated secondary motion keeps hero assets alive between
  // their major action beats without turning every prop into a floating toy.
  const idle = mode === 'trophy' ? 0 : 1;
  const motionY = id === 'ship_bulbous_bow' ? Math.sin(t * 1.55) * 0.022 * idle
    : id === 'dented_golf_ball' ? 0 : Math.sin(t * 2.1) * 0.004 * idle;
  const motionRotX = id === 'ship_bulbous_bow' ? Math.sin(t * 1.15) * 0.018 * idle : 0;
  const motionRotY = id === 'dented_golf_ball' ? t * 0.72 * idle
    : id === 'generic_wheel' || id === 'train_coned_wheel' ? t * 0.9 * idle : 0;
  const motionRotZ = id === 'heavy_anchor_chain' ? Math.sin(t * 1.7) * 0.035 * idle
    : id === 'wavy_brick_wall' && !isFix ? Math.sin(t * 2.2) * 0.018 * idle : 0;
  return <group scale={scale} position={[0, motionY, 0]} rotation={[motionRotX, motionRotY, motionRotZ]}>{body}</group>;
};

// ---------------------------------------------------------------- Dynamic Stress-Test Lab FX (Set B, S3 vs S4)
export const StressTestFx: React.FC<{
  fx: StressFx;
  isFix: boolean;
  t: number;
}> = ({ fx, isFix, t }) => {
  const phase = t * 3.8;

  switch (fx) {
    case 'load':
      // Pulsing heavy downward force arrows on rival vs calm distributed arrows on fix
      return (
        <group position={[0, 1.76, -0.22]}>
          {[-0.36, 0, 0.36].map((ax, i) => {
            const bob = Math.sin(phase * 1.4 + i * 0.7) * (isFix ? 0.025 : 0.065);
            const col = isFix ? '#6BF2A6' : '#FF5A6E';
            return (
              <group key={ax} position={[ax, bob, 0]}>
                <mesh position={[0, 0.08, 0]}>
                  <cylinderGeometry args={[0.025, 0.025, 0.16, 10]} />
                  <meshBasicMaterial color={col} toneMapped={false} />
                </mesh>
                <mesh position={[0, -0.02, 0]} rotation={[Math.PI, 0, 0]}>
                  <coneGeometry args={[0.072, 0.12, 10]} />
                  <meshBasicMaterial color={col} toneMapped={false} />
                </mesh>
              </group>
            );
          })}
        </group>
      );

    case 'wave':
      // Ocean waves slamming vs smoothly cancelled horizontal water crests
      return (
        <group position={[0, 1.06, -0.25]}>
          {[0, 1, 2, 3, 4].map((i) => {
            const x = -0.78 + ((phase * 0.28 + i * 0.38) % 1.56);
            const h = isFix ? 0.06 + 0.025 * Math.sin(phase + i) : 0.16 + 0.11 * Math.abs(Math.sin(phase * 1.2 + i));
            return (
              <mesh key={i} position={[x, h / 2, 0.06 * Math.sin(i * 2)]}>
                <boxGeometry args={[0.2, h, 0.42]} />
                <meshBasicMaterial color={isFix ? '#66E8FF' : '#3C88FF'} transparent opacity={isFix ? 0.72 : 0.85} toneMapped={false} />
              </mesh>
            );
          })}
        </group>
      );

    case 'electric':
      // Red danger arcs on rival vs calm grounded green energy pulse on fix
      return (
        <group position={[0, 1.38, -0.18]}>
          {[0, 1, 2, 3].map((i) => {
            const pulse = 0.5 + 0.5 * Math.sin(phase * 3.0 + i * 1.9);
            const x = isFix ? 0.32 + i * 0.14 : -0.1 + (i - 1.5) * 0.24;
            const y = isFix ? 0.14 - i * 0.04 : 0.08 * Math.sin(phase * 4 + i * 2);
            return (
              <mesh key={i} position={[x, y, 0.08]} rotation={[0, 0, isFix ? 0 : (i % 2 === 0 ? 0.8 : -0.8)]}>
                <boxGeometry args={[isFix ? 0.1 : 0.18, isFix ? 0.032 : 0.04, 0.02]} />
                <meshBasicMaterial color={isFix ? '#6BF2A6' : (pulse > 0.5 ? '#FF4B5C' : '#FFE066')} transparent opacity={0.9} toneMapped={false} />
              </mesh>
            );
          })}
        </group>
      );

    case 'vibration':
      // Expanding red quake rings on rival vs tiny damped cyan ring on fix
      return (
        <group position={[0, 1.35, -0.25]}>
          {[0, 1, 2].map((i) => {
            const u = (phase * 0.32 + i / 3) % 1;
            const r = isFix ? 0.38 + u * 0.16 : 0.45 + u * 0.65;
            return (
              <mesh key={i} rotation={[0, 0, 0]}>
                <torusGeometry args={[r, isFix ? 0.015 : 0.028, 8, 32]} />
                <meshBasicMaterial color={isFix ? '#68F0FF' : '#FF5B8A'} transparent opacity={clamp((1 - u) * 0.85, 0.08, 0.85)} toneMapped={false} />
              </mesh>
            );
          })}
        </group>
      );

    case 'visibility':
      // Thick fog blobs obscuring rival vs bright sweeping beacon cone on fix
      return isFix ? (
        <group position={[0.04, 1.68, -0.25]} rotation={[0, 0, -Math.PI / 2 + Math.sin(t * 1.4) * 0.12]}>
          <mesh position={[0, 0.68, 0]}>
            <coneGeometry args={[0.28, 1.3, 18, 1, true]} />
            <meshBasicMaterial color="#FFF3A8" transparent opacity={0.42} side={THREE.DoubleSide} depthWrite={false} toneMapped={false} />
          </mesh>
        </group>
      ) : (
        <group position={[0, 1.4, -0.05]}>
          {[0, 1, 2, 3].map((i) => (
            <mesh key={i} position={[(i - 1.5) * 0.28 + Math.sin(t + i) * 0.08, (i % 2) * 0.16, 0.2]}>
              <sphereGeometry args={[0.22, 12, 10]} />
              <meshBasicMaterial color="#AEB7C4" transparent opacity={0.45} depthWrite={false} />
            </mesh>
          ))}
        </group>
      );

    case 'airflow':
    default:
      return isFix ? (
        <group>
          {[-0.36, -0.18, 0, 0.18, 0.36].map((off, i) => (
            <group key={i} position={[0, 1.32 + off * 0.92, -0.25 + (i % 2 === 0 ? 0.12 : -0.12)]}>
              <mesh position={[0.05 + ((phase + i * 0.5) % 1.45), 0, 0]} rotation={[0, 0, Math.PI / 2]}>
                <capsuleGeometry args={[0.022, 0.48, 6, 12]} />
                <meshBasicMaterial color={i % 2 === 0 ? '#68F0FF' : '#FFD470'} transparent opacity={0.92} toneMapped={false} />
              </mesh>
              <mesh position={[0.72, Math.sign(off || 1) * 0.05, 0]} rotation={[0, 0, Math.PI / 2]}>
                <cylinderGeometry args={[0.014, 0.014, 1.55, 8]} />
                <meshBasicMaterial color="#5EE8FF" transparent opacity={0.42} toneMapped={false} />
              </mesh>
            </group>
          ))}
        </group>
      ) : (
        <group>
          {[0, 1, 2, 3, 4, 5, 6].map((i) => {
            const x = 0.42 + ((phase * 0.35 + i * 0.34) % 1.45);
            const r = 0.14 + (x - 0.35) * 0.28;
            return (
              <mesh
                key={i}
                position={[x, 1.32 + Math.sin(phase + i * 1.4) * (0.18 + (i % 3) * 0.12), -0.25 + Math.cos(phase * 0.8 + i) * 0.14]}
              >
                <sphereGeometry args={[r, 16, 12]} />
                <meshBasicMaterial color={i % 2 === 0 ? '#FF4F88' : '#D93BFF'} transparent opacity={clamp(0.68 - (x - 0.4) * 0.32, 0.15, 0.7)} toneMapped={false} />
              </mesh>
            );
          })}
        </group>
      );
  }
};
