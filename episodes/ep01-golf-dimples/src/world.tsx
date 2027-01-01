// Episode world engine: 3 physical sets far apart (Set A stage x=0, Set B stress-test lab x=80, Set C workshop x=160).
// Dynamically swaps backdrop scenery, ground textures, framing props, hero 3D objects, stress-test FX, signs, and trophies per script.
import React, { useMemo } from 'react';
import { Atmosphere } from './atmosphere';
import * as THREE from 'three';
import { getInputProps } from 'remotion';
import { V3, palette, sunDir, shotNo, todOf, groundY, GOLF_POS, TUNNEL_POS, SHOP_POS, TEE_BALL_POS, TUNNEL_BALL_SMOOTH, T, clamp } from './cues';
import type { Actor } from './cast';
import { skyMaterial } from './nature';
import { ct, glowTex, surfaceTex } from './tex2';
import { EpisodeProp, StressTestFx, normalizePropId, type SceneAssets, type GroundStyle, type StressFx, type HeroPropId } from './episodeProps';
import { getShotAssetSpecifications, inferHeroPropFromAssets, inferGroundStyleFromAssets, inferBackdropModeFromAssets } from './shotAssets';

export type FxLight = { pos: V3; col: string; i: number };

type WorldSigns = {
  show_board?: boolean;
  board_title?: string;
  board_sub?: string;
  s3_title?: string;
  s3_sub?: string;
  s4_title?: string;
  s4_sub?: string;
  ep_label?: string;
  ep_sub?: string;
  next_label?: string;
  next_sub?: string;
};

type ThemeSurfaces = {
  grassTint?: string;
  pad?: string;
  tunnelFloor?: string;
  tunnelWall?: string;
  bench?: string;
  shopFloor?: string;
  shopWall?: string;
};

type WorldProps = {
  backdrop?: string;
  track?: string;
  signs?: WorldSigns;
  theme?: { accent?: string; surfaces?: ThemeSurfaces };
  sceneAssets?: SceneAssets;
};

const readWorldProps = (): WorldProps =>
  typeof getInputProps === 'function' ? (getInputProps() as WorldProps) : {};

const DEFAULT_GROUND_BY_BACKDROP: Record<string, GroundStyle> = {
  town: 'street',
  highway: 'asphalt',
  track: 'asphalt',
  harbor: 'dock',
  airport: 'runway',
  city: 'plaza',
  castle: 'cobble',
};

const resolveSceneAssets = (wp: WorldProps, t = 0) => {
  const sa = wp.sceneAssets ?? {};
  const assetSpec = getShotAssetSpecifications(t);
  const inferredProp = inferHeroPropFromAssets(assetSpec);
  const inferredGround = inferGroundStyleFromAssets(assetSpec);
  const backdrop = inferBackdropModeFromAssets(assetSpec, wp.backdrop || 'town');
  const heroFallback = wp.track === 'weird_rules' ? 'generic_beam' : 'dented_golf_ball';
  const heroProp: HeroPropId = normalizePropId(inferredProp || sa.heroProp, heroFallback);
  const nextProp: HeroPropId = normalizePropId(sa.nextProp, heroProp === 'dented_golf_ball' ? 'wooden_f1_plank' : 'dented_golf_ball');
  const previousProp: HeroPropId | null = sa.previousProp ? normalizePropId(sa.previousProp, 'dented_golf_ball') : null;
  const groundFallback: GroundStyle = wp.track !== 'weird_rules' && heroProp === 'dented_golf_ball'
    ? 'fairway'
    : (DEFAULT_GROUND_BY_BACKDROP[backdrop] || 'fairway');
  const validGrounds = new Set<GroundStyle>(['fairway', 'asphalt', 'dock', 'runway', 'plaza', 'cobble', 'street']);
  const groundStyle: GroundStyle = inferredGround && validGrounds.has(inferredGround as GroundStyle) ? inferredGround as GroundStyle : (sa.groundStyle && validGrounds.has(sa.groundStyle) ? sa.groundStyle : groundFallback);
  const validFx = new Set<StressFx>(['airflow', 'load', 'wave', 'electric', 'vibration', 'visibility']);
  const stressFx: StressFx = sa.stressFx && validFx.has(sa.stressFx) ? sa.stressFx : 'airflow';
  return { backdrop, heroProp, nextProp, previousProp, groundStyle, stressFx };
};

// Match all script-authored environment details and extra props to the actual active set.
// Weird Rules stays in its story-authored location; Physics uses the three-stage proof/reveal layout.
const sceneBaseForShot = (t: number): V3 => {
  const n = shotNo(t);
  return n <= 2 ? GOLF_POS : n <= 4 ? TUNNEL_POS : SHOP_POS;
};

const LAB_COLORS: Record<StressFx, { intake: string; rival: string; fix: string }> = {
  airflow: { intake: '#5EE8FF', rival: '#FF6B9C', fix: '#FFD470' },
  load: { intake: '#FFB347', rival: '#FF5A6E', fix: '#6BF2A6' },
  wave: { intake: '#3BA8FF', rival: '#5588FF', fix: '#66E8FF' },
  electric: { intake: '#FFE066', rival: '#FF4B5C', fix: '#6BF2A6' },
  vibration: { intake: '#FF70A6', rival: '#FF5B8A', fix: '#68F0FF' },
  visibility: { intake: '#FFF3A8', rival: '#9DA9BA', fix: '#FFE082' },
};

export function fxLights(t: number): FxLight[] {
  const n = shotNo(t);
  if (readWorldProps().track === 'weird_rules' && n < 5) return [];
  if (n === 3 || n === 4) {
    const { stressFx } = resolveSceneAssets(readWorldProps(), t);
    const lc = LAB_COLORS[stressFx];
    return [
      { pos: [TUNNEL_POS[0] - 1.55, 1.45, TUNNEL_POS[2] + 0.15], col: lc.intake, i: 9.5 },
      { pos: [TUNNEL_POS[0] + 1.2, 2.35, TUNNEL_POS[2] + 0.85], col: n === 3 ? lc.rival : lc.fix, i: 4.5 },
    ];
  }
  if (n === 5) {
    // Warm tungsten workshop lamp casting angled golden light across trophy shelf
    return [
      { pos: [SHOP_POS[0] + 0.45, 2.28, SHOP_POS[2] + 0.12], col: '#FFD08A', i: 14.0 },
    ];
  }
  return [];
}

// ---------------------------------------------------------------- procedural textures
const grassTex = () => ct('fairwayGrass', 512, 512, (g, r) => {
  g.fillStyle = '#4B8B43';
  g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 8; i++) {
    g.fillStyle = i % 2 === 0 ? 'rgba(98,162,72,0.32)' : 'rgba(34,74,38,0.22)';
    g.fillRect(0, i * 64, 512, 64);
  }
  for (let i = 0; i < 9000; i++) {
    g.fillStyle = i % 3 === 0 ? 'rgba(130,192,88,0.26)' : 'rgba(26,56,30,0.24)';
    g.fillRect(r() * 512, r() * 512, 2, 4 + r() * 4);
  }
}, { repeat: [12, 12] });

const asphaltTex = () => ct('roadAsphalt', 512, 512, (g, r) => {
  g.fillStyle = '#363A42';
  g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 7000; i++) {
    const v = 42 + ((r() * 38) | 0);
    g.fillStyle = `rgb(${v},${v + 2},${v + 6})`;
    g.fillRect(r() * 512, r() * 512, 3, 3);
  }
  g.fillStyle = 'rgba(240,196,82,0.58)';
  g.fillRect(0, 248, 512, 14);
}, { repeat: [10, 10] });

const dockTex = () => ct('harborDock', 512, 512, (g, r) => {
  g.fillStyle = '#6E523B';
  g.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 512; y += 64) {
    const shade = 0.85 + r() * 0.25;
    g.fillStyle = `rgb(${Math.round(126 * shade)},${Math.round(92 * shade)},${Math.round(64 * shade)})`;
    g.fillRect(0, y + 2, 512, 60);
    g.fillStyle = 'rgba(28,18,10,0.55)';
    g.fillRect(0, y, 512, 3);
    for (let x = 28; x < 512; x += 128) {
      g.fillStyle = '#2B2420';
      g.beginPath(); g.arc(x, y + 16, 4, 0, Math.PI * 2); g.fill();
      g.beginPath(); g.arc(x, y + 48, 4, 0, Math.PI * 2); g.fill();
    }
  }
}, { repeat: [14, 14] });

const runwayTex = () => ct('airportRunway', 512, 512, (g, r) => {
  g.fillStyle = '#6F757D';
  g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 4000; i++) {
    const v = 98 + ((r() * 34) | 0);
    g.fillStyle = `rgb(${v},${v + 2},${v + 4})`;
    g.fillRect(r() * 512, r() * 512, 4, 4);
  }
  g.strokeStyle = 'rgba(42,46,52,0.45)';
  g.lineWidth = 4;
  for (let k = 0; k <= 512; k += 128) {
    g.beginPath(); g.moveTo(k, 0); g.lineTo(k, 512); g.stroke();
    g.beginPath(); g.moveTo(0, k); g.lineTo(512, k); g.stroke();
  }
  g.fillStyle = 'rgba(248,244,230,0.58)';
  g.fillRect(244, 32, 24, 180);
  g.fillRect(244, 290, 24, 180);
}, { repeat: [10, 10] });

const plazaTex = () => ct('cityPlaza', 512, 512, (g, r) => {
  g.fillStyle = '#9BA2AB';
  g.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 512; y += 64) {
    for (let x = 0; x < 512; x += 64) {
      const shade = 0.9 + r() * 0.16;
      const v = Math.round(158 * shade);
      g.fillStyle = `rgb(${v},${v + 3},${v + 9})`;
      g.fillRect(x + 2, y + 2, 60, 60);
    }
  }
}, { repeat: [14, 14] });

const cobbleTex = () => ct('castleCobble', 512, 512, (g, r) => {
  g.fillStyle = '#4B4843';
  g.fillRect(0, 0, 512, 512);
  for (let row = 0; row < 10; row++) {
    const off = row % 2 === 0 ? 0 : 28;
    for (let col = -1; col < 10; col++) {
      const shade = 0.72 + r() * 0.42;
      g.fillStyle = `rgb(${Math.round(122 * shade)},${Math.round(118 * shade)},${Math.round(110 * shade)})`;
      g.beginPath();
      g.roundRect(off + col * 58 + 3, row * 52 + 3, 50, 44, 8);
      g.fill();
    }
  }
}, { repeat: [14, 14] });

const streetTex = () => ct('townStreet', 512, 512, (g, r) => {
  g.fillStyle = '#8A8378';
  g.fillRect(0, 0, 512, 512);
  for (let row = 0; row < 8; row++) {
    const off = row % 2 === 0 ? 0 : 32;
    for (let col = -1; col < 9; col++) {
      const shade = 0.85 + r() * 0.25;
      g.fillStyle = `rgb(${Math.round(166 * shade)},${Math.round(154 * shade)},${Math.round(138 * shade)})`;
      g.fillRect(off + col * 64 + 2, row * 64 + 2, 60, 60);
    }
  }
}, { repeat: [12, 12] });

const groundTexFor = (style: GroundStyle) => {
  switch (style) {
    case 'asphalt': return asphaltTex();
    case 'dock': return dockTex();
    case 'runway': return runwayTex();
    case 'plaza': return plazaTex();
    case 'cobble': return cobbleTex();
    case 'street': return streetTex();
    case 'fairway':
    default: return grassTex();
  }
};

const padColorFor = (style: GroundStyle, themePad?: string) => {
  switch (style) {
    case 'asphalt': return '#262A30';
    case 'dock': return '#57412F';
    case 'runway': return '#596069';
    case 'plaza': return '#7C8591';
    case 'cobble': return '#645F57';
    case 'street': return '#9E9382';
    case 'fairway':
    default: return themePad || '#5DA34E';
  }
};

const woodTex = () => ct('walnutWood', 512, 256, (g, r) => {
  g.fillStyle = '#5D3C25';
  g.fillRect(0, 0, 512, 256);
  for (let y = 0; y < 256; y += 3) {
    g.strokeStyle = r() < 0.5 ? 'rgba(42,24,12,0.28)' : 'rgba(130,88,52,0.18)';
    g.lineWidth = 2;
    g.beginPath();
    g.moveTo(0, y);
    g.bezierCurveTo(170, y + (r() - 0.5) * 6, 340, y + (r() - 0.5) * 6, 512, y);
    g.stroke();
  }
}, { repeat: [2, 1] });

// ---------------------------------------------------------------- sky
const Sky: React.FC<{ t: number; cam: V3 }> = ({ t, cam }) => {
  const pal = palette(t);
  const sd = sunDir(t);
  const key = pal.zen + pal.hor + sd.map((v) => v.toFixed(2)).join();
  const mat = useMemo(
    () => skyMaterial({ zen: pal.zen, hor: pal.hor, sun: sd, sunCol: pal.sun, cover: pal.cover, belly: pal.belly, base: 1.1, thick: 1.0, scale: 0.9, off: [3.1, 1.7] }),
    [key],
  );
  (mat.uniforms.uOff.value as THREE.Vector2).set(3.1 + t * 0.004, 1.7);
  return <mesh position={cam} material={mat} renderOrder={-10} frustumCulled={false}><sphereGeometry args={[1800, 32, 16]} /></mesh>;
};

const SunGlow: React.FC<{ t: number; cam: V3 }> = ({ t, cam }) => {
  const d = new THREE.Vector3(...sunDir(t)).multiplyScalar(1200);
  const mat = useMemo(
    () => new THREE.MeshBasicMaterial({ map: glowTex(), color: '#FFF4DC', transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, toneMapped: false, opacity: 0.55 }),
    [],
  );
  const p: V3 = [cam[0] + d.x, cam[1] + d.y, cam[2] + d.z];
  return <mesh position={p} material={mat} renderOrder={-6} onUpdate={(m) => m.lookAt(...cam)}><planeGeometry args={[220, 220]} /></mesh>;
};

// ---------------------------------------------------------------- Procedural Background Scenery Packs (houses, bridge, harbor, track, city, airport, castle)
const House: React.FC<{ x: number; z: number; w: number; h: number; wall: string; roof: string; rotY?: number }> = ({ x, z, w, h, wall, roof, rotY = 0 }) => (
  <group position={[x, groundY(x, z), z]} rotation={[0, rotY, 0]}>
    <mesh position={[0, h / 2, 0]} castShadow receiveShadow><boxGeometry args={[w, h, w * 0.85]} /><meshStandardMaterial color={wall} roughness={0.85} /></mesh>
    <mesh position={[0, h + w * 0.3, 0]} rotation={[0, Math.PI / 4, 0]} castShadow><coneGeometry args={[w * 0.78, w * 0.65, 4]} /><meshStandardMaterial color={roof} roughness={0.78} /></mesh>
    <mesh position={[0, h * 0.25, w * 0.43]}><boxGeometry args={[w * 0.24, h * 0.48, 0.06]} /><meshStandardMaterial color="#5B3A26" roughness={0.75} /></mesh>
    <mesh position={[-w * 0.28, h * 0.62, w * 0.43]}><boxGeometry args={[w * 0.2, h * 0.22, 0.05]} /><meshBasicMaterial color="#FFE39E" /></mesh>
    <mesh position={[w * 0.28, h * 0.62, w * 0.43]}><boxGeometry args={[w * 0.2, h * 0.22, 0.05]} /><meshBasicMaterial color="#FFE39E" /></mesh>
    <mesh position={[w * 0.22, h + w * 0.45, -w * 0.12]} castShadow><boxGeometry args={[w * 0.16, w * 0.45, w * 0.16]} /><meshStandardMaterial color="#7B4A3A" roughness={0.9} /></mesh>
  </group>
);

const StreetLamp: React.FC<{ x: number; z: number }> = ({ x, z }) => (
  <group position={[x, groundY(x, z), z]}>
    <mesh position={[0, 1.5, 0]} castShadow><cylinderGeometry args={[0.045, 0.065, 3.0, 8]} /><meshStandardMaterial color="#2C323B" roughness={0.5} metalness={0.5} /></mesh>
    <mesh position={[0, 3.05, 0]}><sphereGeometry args={[0.16, 12, 10]} /><meshBasicMaterial color="#FFF0B8" toneMapped={false} /></mesh>
  </group>
);

const BackdropScenery: React.FC<{
  mode: string;
  accent: string;
  t: number;
  spec?: { dominant_colors?: string[]; architecture_and_landmarks?: string[]; depth_layers_and_details?: string[]; environmental_motion?: string[] };
}> = ({ mode, accent, t, spec }) => {
  // The prompt's per-shot palette now drives actual set dressing, instead of
  // being trapped in metadata or used only by the sky gradient.
  const palette = toStringList(spec?.dominant_colors).filter((v) => /^#[0-9a-f]{6}$/i.test(v.trim())).map((v) => v.trim());
  const wallA = palette[0] ?? '#E6D5BE';
  const wallB = palette[1] ?? '#D3DFE8';
  const roofA = palette[2] ?? '#B8533D';
  const roofB = palette[3] ?? '#485B73';
  switch (mode) {
    case 'forest':
      return (
        <group>
          {[-9, -6, -3, 0, 3, 6, 9].map((x, i) => {
            const h = 3.6 + (i % 3) * 0.8;
            return (
              <group key={'forest-tree-' + i} position={[x, 0, -10 - (i % 2) * 2.2]} rotation={[0, 0, Math.sin(t * 1.1 + i) * 0.025]}>
                <mesh position={[0, h * 0.42, 0]} castShadow><cylinderGeometry args={[0.16, 0.25, h * 0.84, 9]} /><meshStandardMaterial color="#68452F" roughness={0.96} /></mesh>
                <mesh position={[0, h * 0.9, 0]} castShadow><coneGeometry args={[1.15 + (i % 2) * 0.16, 2.35, 9]} /><meshStandardMaterial color={i % 2 ? '#2E7044' : '#3C8650'} roughness={0.92} /></mesh>
                <mesh position={[0, h * 1.14, 0.04]} castShadow><coneGeometry args={[0.82, 1.85, 9]} /><meshStandardMaterial color="#4B985A" roughness={0.92} /></mesh>
              </group>
            );
          })}
          {[-5.5, -1.8, 2.1, 5.4].map((x, i) => (
            <mesh key={'forest-rock-' + i} position={[x, 0.22, -4.8 - (i % 2) * 0.7]} rotation={[0.1 * i, 0.3 * i, 0.08]} castShadow receiveShadow>
              <dodecahedronGeometry args={[0.42 + (i % 2) * 0.12, 1]} />
              <meshStandardMaterial color="#777A70" roughness={0.98} />
            </mesh>
          ))}
        </group>
      );
    case 'park':
      return (
        <group>
          {/* Dedicated public-park layout: winding path, planted borders, trees and period lamps. */}
          <mesh position={[0, 0.045, -8.2]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
            <planeGeometry args={[3.2, 19]} />
            <meshStandardMaterial color="#B7A58A" roughness={0.96} />
          </mesh>
          {[-1, 1].map((side) => (
            <group key={'park-border-' + side}>
              {[-10, -7, -4, -1, 2, 5].map((z, i) => (
                <group key={'park-tree-' + side + '-' + i} position={[side * (3.4 + (i % 2) * 0.55), 0, z]}>
                  <mesh position={[0, 1.05, 0]} castShadow><cylinderGeometry args={[0.13, 0.22, 2.1, 8]} /><meshStandardMaterial color="#68472F" roughness={0.96} /></mesh>
                  <mesh position={[0, 2.45, 0]} castShadow><icosahedronGeometry args={[0.92 + (i % 2) * 0.12, 1]} /><meshStandardMaterial color={i % 2 ? '#3F8050' : '#568C4E'} roughness={0.94} /></mesh>
                  <mesh position={[0.38, 2.2, 0.12]} castShadow><icosahedronGeometry args={[0.48, 1]} /><meshStandardMaterial color="#679A58" roughness={0.94} /></mesh>
                </group>
              ))}
              {[-6, 1].map((z) => (
                <group key={'park-lamp-' + side + '-' + z} position={[side * 2.25, 0, z]}>
                  <mesh position={[0, 1.4, 0]} castShadow><cylinderGeometry args={[0.045, 0.075, 2.8, 8]} /><meshStandardMaterial color="#343B43" metalness={0.65} roughness={0.48} /></mesh>
                  <mesh position={[0, 2.88, 0]} castShadow><boxGeometry args={[0.38, 0.32, 0.38]} /><meshStandardMaterial color="#343B43" metalness={0.6} roughness={0.42} /></mesh>
                  <mesh position={[0, 2.88, 0]}><boxGeometry args={[0.22, 0.18, 0.22]} /><meshBasicMaterial color="#FFE2A2" toneMapped={false} /></mesh>
                </group>
              ))}
            </group>
          ))}
          {[-1, 1].map((side) => (
            <mesh key={'park-planter-' + side} position={[side * 1.95, 0.18, -3.6]} castShadow receiveShadow>
              <boxGeometry args={[0.85, 0.34, 1.15]} />
              <meshStandardMaterial color="#786B59" roughness={0.94} />
            </mesh>
          ))}
        </group>
      );
    case 'town':
      return (
        <group>
          <House x={-4.4} z={-11.2} w={2.8} h={2.3} wall={wallA} roof={roofA} rotY={0.22} />
          <House x={-0.9} z={-14.5} w={3.1} h={2.8} wall={wallB} roof={roofB} rotY={-0.08} />
          <House x={4.3} z={-10.8} w={2.7} h={2.4} wall={wallA} roof={roofA} rotY={-0.25} />
          <House x={8.4} z={-15.2} w={3.4} h={3.0} wall={wallB} roof={roofB} rotY={-0.18} />
          {/* Wooden picket fence across mid-background */}
          <mesh position={[0, 0.56, -6.2]} castShadow><boxGeometry args={[12.5, 0.09, 0.08]} /><meshStandardMaterial color="#D9CFC1" roughness={0.85} /></mesh>
          <mesh position={[0, 0.3, -6.2]} castShadow><boxGeometry args={[12.5, 0.09, 0.08]} /><meshStandardMaterial color="#D9CFC1" roughness={0.85} /></mesh>
          {[-5.5, -4.4, -3.3, -2.2, -1.1, 1.1, 2.2, 3.3, 4.4, 5.5].map((fx) => (
            <mesh key={fx} position={[fx, 0.42, -6.2]} castShadow><boxGeometry args={[0.14, 0.84, 0.1]} /><meshStandardMaterial color="#E6DDD0" roughness={0.82} /></mesh>
          ))}
          <StreetLamp x={-2.8} z={-5.8} />
          <StreetLamp x={3.2} z={-5.8} />
        </group>
      );
    case 'highway':
      return (
        <group>
          {/* Bridge deck & suspension towers in background */}
          <mesh position={[0, 1.4, -12.5]} castShadow><boxGeometry args={[22, 0.45, 2.4]} /><meshStandardMaterial color={wallB} roughness={0.78} /></mesh>
          <mesh position={[0, 1.65, -12.5]}><boxGeometry args={[22, 0.08, 0.25]} /><meshStandardMaterial color="#E8B949" roughness={0.6} /></mesh>
          {[-5.5, 5.5].map((tx) => (
            <group key={tx} position={[tx, 0, -12.5]}>
              <mesh position={[-0.75, 4.2, 0]} castShadow><boxGeometry args={[0.55, 8.4, 0.65]} /><meshStandardMaterial color="#C85140" roughness={0.65} /></mesh>
              <mesh position={[0.75, 4.2, 0]} castShadow><boxGeometry args={[0.55, 8.4, 0.65]} /><meshStandardMaterial color="#C85140" roughness={0.65} /></mesh>
              <mesh position={[0, 7.6, 0]}><boxGeometry args={[2.1, 0.45, 0.5]} /><meshStandardMaterial color="#B54536" roughness={0.65} /></mesh>
              <mesh position={[0, 4.8, 0]}><boxGeometry args={[1.9, 0.35, 0.4]} /><meshStandardMaterial color="#B54536" roughness={0.65} /></mesh>
            </group>
          ))}
          {/* Roadside safety cones & guardrail */}
          <mesh position={[0, 0.46, -5.6]}><boxGeometry args={[12, 0.22, 0.12]} /><meshStandardMaterial color="#9BA3AE" roughness={0.45} metalness={0.5} /></mesh>
          {[-3.4, -2.0, 2.2, 3.6].map((cx) => (
            <group key={cx} position={[cx, groundY(cx, -4.6), -4.6]}>
              <mesh position={[0, 0.26, 0]} castShadow><coneGeometry args={[0.18, 0.52, 10]} /><meshStandardMaterial color="#FF6A2B" roughness={0.6} /></mesh>
              <mesh position={[0, 0.24, 0]}><cylinderGeometry args={[0.11, 0.13, 0.1, 10]} /><meshBasicMaterial color="#F7F5F0" /></mesh>
            </group>
          ))}
          <StreetLamp x={-4.0} z={-6.4} />
          <StreetLamp x={4.1} z={-6.4} />
        </group>
      );
    case 'harbor': {
      const heroBob = Math.sin(t * 1.35) * 0.09;
      const heroRoll = Math.sin(t * 0.9) * 0.025;
      const farBob = Math.cos(t * 1.1) * 0.07;
      const waveDrift = (t * 0.7) % 6;
      return (
        <group>
          {/* Vast deep ocean expanse starting right behind the pier edge (z=-4.2) out to the horizon */}
          <mesh position={[0, -0.32, -84]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
            <planeGeometry args={[280, 160]} />
            <meshStandardMaterial color="#124E78" roughness={0.22} metalness={0.35} />
          </mesh>
          {/* Deeper ocean horizon band for crisp aerial depth */}
          <mesh position={[0, -0.30, -108]} rotation={[-Math.PI / 2, 0, 0]}>
            <planeGeometry args={[280, 68]} />
            <meshStandardMaterial color="#0C3559" roughness={0.28} metalness={0.3} />
          </mesh>
          {/* Animated horizontal wave foam crests drifting toward the pier */}
          {[0, 1, 2, 3, 4, 5, 6].map((i) => {
            const zWave = -5.6 - ((i * 6 + waveDrift) % 42);
            const w = 18 + (i % 3) * 14;
            const xOff = Math.sin(i * 2.1 + t * 0.4) * 3.5;
            return (
              <mesh key={`wv-${i}`} position={[xOff, -0.27, zWave]} rotation={[-Math.PI / 2, 0, 0]}>
                <planeGeometry args={[w, 0.28 + (i % 2) * 0.14]} />
                <meshBasicMaterial color="#CFEFFF" transparent opacity={0.42 - (Math.abs(zWave) / 110)} />
              </mesh>
            );
          })}
          {/* Wooden pier edge beam & pilings separating dock from open ocean */}
          <mesh position={[0, 0.06, -4.15]} castShadow receiveShadow>
            <boxGeometry args={[24, 0.22, 0.48]} />
            <meshStandardMaterial color="#593C28" roughness={0.88} />
          </mesh>
          {[-5.5, -3.5, -1.5, 0.5, 2.5, 4.5, 6.5].map((px, i) => (
            <group key={`pile-${px}`} position={[px, -0.2, -4.2]}>
              <mesh position={[0, 0.45, 0]} castShadow>
                <cylinderGeometry args={[0.17, 0.19, 1.35, 10]} />
                <meshStandardMaterial color={i % 2 === 0 ? '#4D3322' : '#5E3F2A'} roughness={0.9} />
              </mesh>
              <mesh position={[0, 1.15, 0]}>
                <cylinderGeometry args={[0.19, 0.18, 0.08, 10]} />
                <meshStandardMaterial color="#2C323B" roughness={0.5} metalness={0.55} />
              </mesh>
            </group>
          ))}
          {/* Large HERO CARGO SHIP in prime mid-background sightline (camera pans here on "ship"/"cargo"/"boat") */}
          <group position={[2.8, 0.25 + heroBob, -12.0]} rotation={[0, -0.18, heroRoll]}>
            <mesh position={[0, -0.5, 0]} rotation={[-Math.PI / 2, 0, 0]}>
              <planeGeometry args={[8.4, 2.8]} />
              <meshBasicMaterial color="#DDF5FF" transparent opacity={0.52} />
            </mesh>
            <mesh position={[0, -0.28, 0]}><boxGeometry args={[7.4, 0.48, 2.25]} /><meshStandardMaterial color="#1E2836" roughness={0.55} /></mesh>
            <mesh position={[0, 0.28, 0]} castShadow><boxGeometry args={[7.4, 0.92, 2.2]} /><meshStandardMaterial color="#A12E2E" roughness={0.58} /></mesh>
            <mesh position={[-4.05, 0.28, 0]} rotation={[0, Math.PI / 4, 0]} castShadow>
              <boxGeometry args={[1.55, 0.92, 1.55]} />
              <meshStandardMaterial color="#A12E2E" roughness={0.58} />
            </mesh>
            <mesh position={[2.35, 1.45, 0]} castShadow><boxGeometry args={[1.65, 1.55, 1.65]} /><meshStandardMaterial color="#F1F0EA" roughness={0.58} /></mesh>
            <mesh position={[2.35, 2.45, 0]}><boxGeometry args={[1.85, 0.55, 1.9]} /><meshStandardMaterial color="#ECEBE4" roughness={0.55} /></mesh>
            <mesh position={[1.41, 2.48, 0]}><boxGeometry args={[0.05, 0.28, 1.55]} /><meshBasicMaterial color="#8BE2FF" /></mesh>
            <mesh position={[2.35, 2.48, 0.96]}><boxGeometry args={[1.5, 0.26, 0.05]} /><meshBasicMaterial color="#8BE2FF" /></mesh>
            <mesh position={[2.95, 2.95, 0]}><cylinderGeometry args={[0.24, 0.3, 0.95, 10]} /><meshStandardMaterial color="#D94A32" roughness={0.6} /></mesh>
            <mesh position={[3.2 + (t % 2) * 0.45, 3.6 + (t % 2) * 0.35, 0]}>
              <sphereGeometry args={[0.28 + (t % 2) * 0.14, 10, 8]} />
              <meshBasicMaterial color="#ECEFF4" transparent opacity={0.55 - (t % 2) * 0.22} />
            </mesh>
            <mesh position={[-1.95, 1.05, -0.35]}><boxGeometry args={[1.9, 0.72, 1.0]} /><meshStandardMaterial color="#E08B2C" roughness={0.68} /></mesh>
            <mesh position={[-1.95, 1.05, 0.58]}><boxGeometry args={[1.9, 0.72, 0.72]} /><meshStandardMaterial color="#2C6B94" roughness={0.68} /></mesh>
            <mesh position={[-0.05, 1.05, -0.25]}><boxGeometry args={[1.7, 0.72, 1.2]} /><meshStandardMaterial color="#2D8B75" roughness={0.68} /></mesh>
            <mesh position={[-0.05, 1.76, -0.25]}><boxGeometry args={[1.55, 0.68, 1.05]} /><meshStandardMaterial color="#D9B13B" roughness={0.68} /></mesh>
            <mesh position={[-3.3, 1.7, 0]}><cylinderGeometry args={[0.04, 0.06, 2.2, 8]} /><meshStandardMaterial color="#2B333E" roughness={0.5} /></mesh>
          </group>
          {/* Second distant ship on the left for deep harbor scale */}
          <group position={[-4.8, 0.18 + farBob, -18.5]} rotation={[0, 0.24, -heroRoll * 0.7]}>
            <mesh position={[0, -0.4, 0]} rotation={[-Math.PI / 2, 0, 0]}>
              <planeGeometry args={[6.2, 2.0]} />
              <meshBasicMaterial color="#D4F2FF" transparent opacity={0.38} />
            </mesh>
            <mesh position={[0, 0.18, 0]}><boxGeometry args={[5.4, 0.75, 1.6]} /><meshStandardMaterial color="#243B5E" roughness={0.6} /></mesh>
            <mesh position={[-1.4, 0.98, 0]}><boxGeometry args={[1.25, 1.05, 1.25]} /><meshStandardMaterial color="#ECEBE6" roughness={0.6} /></mesh>
            <mesh position={[0.7, 0.82, 0]}><boxGeometry args={[1.6, 0.62, 1.1]} /><meshStandardMaterial color="#C9593B" roughness={0.7} /></mesh>
            <mesh position={[1.9, 1.35, 0]}><cylinderGeometry args={[0.035, 0.05, 1.7, 8]} /><meshStandardMaterial color="#2C3542" /></mesh>
          </group>
          {/* Striped Lighthouse on rocky shoal */}
          <group position={[7.4, -0.22, -14.2]}>
            <mesh position={[0, 0.22, 0]}><cylinderGeometry args={[1.6, 2.1, 0.65, 10]} /><meshStandardMaterial color="#596068" roughness={0.95} /></mesh>
            {[0, 1, 2, 3, 4].map((i) => (
              <mesh key={i} position={[0, 0.85 + i * 1.15, 0]} castShadow><cylinderGeometry args={[0.85 - i * 0.08, 0.95 - i * 0.08, 1.15, 14]} /><meshStandardMaterial color={i % 2 === 0 ? '#F2EEE6' : '#C93D38'} roughness={0.75} /></mesh>
            ))}
            <mesh position={[0, 6.55, 0]}><cylinderGeometry args={[0.55, 0.55, 0.8, 12]} /><meshBasicMaterial color="#FFF3A8" toneMapped={false} /></mesh>
            <mesh position={[0, 7.25, 0]}><coneGeometry args={[0.72, 0.85, 12]} /><meshStandardMaterial color="#242B36" roughness={0.6} /></mesh>
          </group>
          {/* Dock crates */}
          {[-2.8, -2.0, 2.5].map((dx, i) => (
            <mesh key={dx} position={[dx, 0.42, -3.55 - (i % 2) * 0.35]} castShadow><boxGeometry args={[0.78, 0.78, 0.78]} /><meshStandardMaterial color={i % 2 === 0 ? '#A67A4B' : '#7A5938'} roughness={0.85} /></mesh>
          ))}
        </group>
      );
    }
    case 'airport':
      return (
        <group>
          {/* Hangar arch */}
          <mesh position={[-3.2, 0.2, -13.5]} rotation={[Math.PI / 2, 0, 0]} castShadow><cylinderGeometry args={[3.4, 3.4, 5.2, 20, 1, false, 0, Math.PI]} /><meshStandardMaterial color="#6D7A8A" roughness={0.65} /></mesh>
          <mesh position={[-3.2, 1.3, -10.9]}><boxGeometry args={[4.4, 2.4, 0.15]} /><meshStandardMaterial color="#25303F" roughness={0.7} /></mesh>
          {/* Control tower */}
          <group position={[4.2, 0, -12.5]}>
            <mesh position={[0, 3.2, 0]} castShadow><cylinderGeometry args={[0.65, 0.9, 6.4, 12]} /><meshStandardMaterial color="#D9DEE6" roughness={0.7} /></mesh>
            <mesh position={[0, 6.9, 0]}><cylinderGeometry args={[1.35, 1.0, 1.2, 12]} /><meshStandardMaterial color="#40789C" roughness={0.25} metalness={0.45} /></mesh>
            <mesh position={[0, 7.65, 0]}><coneGeometry args={[1.55, 0.65, 12]} /><meshStandardMaterial color="#2C3542" roughness={0.6} /></mesh>
            <mesh position={[0, 8.2, 0]}><sphereGeometry args={[0.16, 10, 8]} /><meshBasicMaterial color="#FF4E4E" toneMapped={false} /></mesh>
          </group>
          {/* Runway edge beacon markers */}
          {[-4.2, -2.1, 2.1, 4.2].map((rx) => (
            <mesh key={rx} position={[rx, 0.22, -5.2]}><sphereGeometry args={[0.1, 8, 8]} /><meshBasicMaterial color={accent} toneMapped={false} /></mesh>
          ))}
        </group>
      );
    case 'track':
      return (
        <group>
          {/* Tiered grandstands */}
          <group position={[0, 0, -13.5]}>
            <mesh position={[0, 0.8, 0]} castShadow><boxGeometry args={[14, 1.6, 2.2]} /><meshStandardMaterial color="#3A4252" roughness={0.75} /></mesh>
            <mesh position={[0, 1.9, -0.6]} castShadow><boxGeometry args={[14, 1.4, 2.0]} /><meshStandardMaterial color="#B83B3B" roughness={0.75} /></mesh>
            <mesh position={[0, 3.1, -1.2]} castShadow><boxGeometry args={[14, 1.4, 1.8]} /><meshStandardMaterial color="#DCE2EB" roughness={0.75} /></mesh>
          </group>
          {/* Red-white track curbs & tire stacks */}
          {[-4.8, -3.6, -2.4, 2.4, 3.6, 4.8].map((cx, i) => (
            <mesh key={cx} position={[cx, 0.14, -4.8]}><boxGeometry args={[1.15, 0.26, 0.55]} /><meshStandardMaterial color={i % 2 === 0 ? '#D93B3B' : '#F4F2ED'} roughness={0.65} /></mesh>
          ))}
          {[-3.9, 4.1].map((tx) => (
            <group key={tx} position={[tx, 0, -5.7]}>
              {[0.18, 0.48, 0.78].map((ty) => (
                <mesh key={ty} position={[0, ty, 0]} castShadow><cylinderGeometry args={[0.38, 0.38, 0.28, 14]} /><meshStandardMaterial color="#1F2126" roughness={0.92} /></mesh>
              ))}
            </group>
          ))}
        </group>
      );
    case 'city':
      return (
        <group>
          {[
            [-6.5, -15, 2.6, 7.2, '#344057'],
            [-3.5, -13.5, 2.4, 9.6, '#434E66'],
            [0.2, -16.5, 2.8, 11.2, '#2C384D'],
            [3.8, -13.8, 2.4, 8.8, '#4D475E'],
            [6.8, -15.2, 2.6, 7.5, '#334252'],
          ].map(([bx, bz, bw, bh, bc], i) => (
            <group key={i} position={[bx as number, 0, bz as number]}>
              <mesh position={[0, (bh as number) / 2, 0]} castShadow><boxGeometry args={[bw as number, bh as number, 2.2]} /><meshStandardMaterial color={bc as string} roughness={0.7} /></mesh>
              {[-0.55, 0.55].map((wx) =>
                [1.8, 3.2, 4.6, 6.0].filter((wy) => wy < (bh as number) - 0.8).map((wy) => (
                  <mesh key={`${wx}-${wy}`} position={[wx, wy, 1.12]}><boxGeometry args={[0.42, 0.58, 0.04]} /><meshBasicMaterial color={(i + wy) % 2 === 0 ? '#FFE39E' : '#9EDBFF'} /></mesh>
                )),
              )}
            </group>
          ))}
          <StreetLamp x={-3.4} z={-5.4} />
          <StreetLamp x={3.6} z={-5.4} />
        </group>
      );
    case 'castle':
      return (
        <group>
          <mesh position={[0, 2.4, -12.8]} castShadow><boxGeometry args={[14, 4.8, 2.4]} /><meshStandardMaterial color="#8A857C" roughness={0.92} /></mesh>
          {[-5.5, 0, 5.5].map((tx) => (
            <group key={tx} position={[tx, 0, -12.5]}>
              <mesh position={[0, 3.6, 0]} castShadow><cylinderGeometry args={[1.35, 1.5, 7.2, 12]} /><meshStandardMaterial color="#7C776E" roughness={0.9} /></mesh>
              <mesh position={[0, 8.1, 0]}><coneGeometry args={[1.65, 2.1, 12]} /><meshStandardMaterial color="#6D2F32" roughness={0.75} /></mesh>
              <mesh position={[0, 4.2, 1.45]}><boxGeometry args={[0.6, 1.6, 0.06]} /><meshStandardMaterial color="#A83232" roughness={0.7} /></mesh>
            </group>
          ))}
          <StreetLamp x={-3.2} z={-5.5} />
          <StreetLamp x={3.4} z={-5.5} />
        </group>
      );
    default:
      return null;
  }
};

// ---------------------------------------------------------------- Dynamic Stage Framing Props (replaces fixed golf trees)
const StageFraming: React.FC<{ style: GroundStyle; accent: string }> = ({ style, accent }) => {
  switch (style) {
    case 'dock':
      return (
        <group>
          {[-4.2, -2.6, 2.8, 4.4].map((x) => (
            <group key={x} position={[x, 0, -4.4]}>
              <mesh position={[0, 0.36, 0]} castShadow><cylinderGeometry args={[0.14, 0.17, 0.72, 12]} /><meshStandardMaterial color="#4B3829" roughness={0.88} /></mesh>
              <mesh position={[0, 0.56, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.17, 0.032, 6, 16]} /><meshStandardMaterial color="#C8B088" roughness={0.92} /></mesh>
            </group>
          ))}
        </group>
      );
    case 'runway':
      return (
        <group>
          {/* Red-white windsock mast */}
          <group position={[-4.2, 0, -6.8]}>
            <mesh position={[0, 1.8, 0]} castShadow><cylinderGeometry args={[0.04, 0.055, 3.6, 8]} /><meshStandardMaterial color="#CFD5DF" metalness={0.5} roughness={0.45} /></mesh>
            {[0, 1, 2].map((i) => (
              <mesh key={i} position={[0.28 + i * 0.24, 3.45, 0]} rotation={[0, 0, Math.PI / 2]}>
                <cylinderGeometry args={[0.14 - i * 0.025, 0.16 - i * 0.025, 0.22, 10]} />
                <meshStandardMaterial color={i % 2 === 0 ? '#E0483A' : '#F6F4EF'} roughness={0.7} />
              </mesh>
            ))}
          </group>
          {/* Taxiway edge cones */}
          {[-3.2, 3.4].map((x) => (
            <mesh key={x} position={[x, 0.22, -4.6]} castShadow><coneGeometry args={[0.16, 0.44, 10]} /><meshStandardMaterial color="#E6B83A" roughness={0.6} /></mesh>
          ))}
        </group>
      );
    case 'asphalt':
      return (
        <group>
          {[-4.6, -3.2, 3.2, 4.6].map((x) => (
            <group key={x} position={[x, 0, -4.2]}>
              <mesh position={[0, 0.38, 0]} castShadow><cylinderGeometry args={[0.06, 0.08, 0.76, 10]} /><meshStandardMaterial color="#586170" roughness={0.45} metalness={0.55} /></mesh>
              <mesh position={[0, 0.68, 0]}><cylinderGeometry args={[0.068, 0.068, 0.12, 10]} /><meshBasicMaterial color={accent} /></mesh>
            </group>
          ))}
        </group>
      );
    case 'cobble':
      return (
        <group>
          {[-3.6, 3.6].map((x) => (
            <group key={x} position={[x, 0, -4.5]}>
              <mesh position={[0, 0.55, 0]} castShadow><cylinderGeometry args={[0.12, 0.18, 1.1, 10]} /><meshStandardMaterial color="#5F5A52" roughness={0.9} /></mesh>
              <mesh position={[0, 1.16, 0]}><cylinderGeometry args={[0.24, 0.14, 0.18, 10]} /><meshStandardMaterial color="#2C2826" roughness={0.6} metalness={0.5} /></mesh>
              <mesh position={[0, 1.32, 0]}><sphereGeometry args={[0.12, 10, 8]} /><meshBasicMaterial color="#FFA845" toneMapped={false} /></mesh>
            </group>
          ))}
          {[[-7.2, -11.5, 2.2], [7.8, -11.8, 2.5]].map(([x, z, r], i) => (
            <group key={i} position={[x, 0, z]}>
              <mesh position={[0, r * 0.5, 0]} castShadow><cylinderGeometry args={[r * 0.09, r * 0.14, r, 8]} /><meshStandardMaterial color="#4D3728" roughness={0.9} /></mesh>
              <mesh position={[0, r * 1.4, 0]} castShadow><coneGeometry args={[r * 0.42, r * 1.8, 10]} /><meshStandardMaterial color="#2B4B33" roughness={0.86} /></mesh>
            </group>
          ))}
        </group>
      );
    case 'plaza':
      return (
        <group>
          {[-3.8, 3.8].map((x) => (
            <group key={x} position={[x, 0, -4.6]}>
              <mesh position={[0, 0.34, 0]} castShadow><boxGeometry args={[0.92, 0.68, 0.92]} /><meshStandardMaterial color="#6D7682" roughness={0.78} /></mesh>
              <mesh position={[0, 1.1, 0]} castShadow><cylinderGeometry args={[0.07, 0.09, 0.85, 8]} /><meshStandardMaterial color="#5A4232" roughness={0.9} /></mesh>
              <mesh position={[0, 1.72, 0]} castShadow><sphereGeometry args={[0.55, 14, 10]} /><meshStandardMaterial color="#3A7A49" roughness={0.82} /></mesh>
            </group>
          ))}
        </group>
      );
    case 'street':
      return (
        <group>
          {[-3.8, 3.8].map((x, i) => (
            <group key={x} position={[x, 0, -4.8]}>
              <mesh position={[0, 0.25, 0]} castShadow><boxGeometry args={[0.85, 0.5, 0.85]} /><meshStandardMaterial color="#7C5642" roughness={0.88} /></mesh>
              <mesh position={[0, 0.72, 0]} castShadow><dodecahedronGeometry args={[0.52, 1]} /><meshStandardMaterial color={i === 0 ? '#3E7A3E' : '#4C8B42'} roughness={0.86} /></mesh>
            </group>
          ))}
          {[[-7.2, -11.5, 1.9], [7.8, -11.8, 2.2]].map(([x, z, r], i) => (
            <group key={i} position={[x, groundY(x, z), z]}>
              <mesh position={[0, r * 0.55, 0]} castShadow><cylinderGeometry args={[r * 0.12, r * 0.18, r * 1.1, 10]} /><meshStandardMaterial color="#5B3D28" roughness={0.9} /></mesh>
              <mesh position={[0, r * 1.35, 0]} castShadow><dodecahedronGeometry args={[r * 0.85, 1]} /><meshStandardMaterial color={i % 2 === 0 ? '#2F6C36' : '#3C7E3D'} roughness={0.86} /></mesh>
            </group>
          ))}
        </group>
      );
    case 'fairway':
    default:
      return (
        <group>
          {[[-7.2, -11.5, 1.9], [7.8, -11.8, 2.2], [-10.5, -18, 2.8], [11.2, -19.5, 3.0]].map(([x, z, r], i) => (
            <group key={i} position={[x, groundY(x, z), z]}>
              <mesh position={[0, r * 0.55, 0]} castShadow><cylinderGeometry args={[r * 0.12, r * 0.18, r * 1.1, 10]} /><meshStandardMaterial color="#5B3D28" roughness={0.9} /></mesh>
              <mesh position={[0, r * 1.35, 0]} castShadow><dodecahedronGeometry args={[r * 0.85, 1]} /><meshStandardMaterial color={i % 2 === 0 ? '#2F6C36' : '#3C7E3D'} roughness={0.86} /></mesh>
            </group>
          ))}
        </group>
      );
  }
};

// ---------------------------------------------------------------- Set A: Hero Stage (S1, S2)
const GolfSet: React.FC<{ t: number }> = ({ t }) => {
  const wp = readWorldProps();
  const surf = wp.theme?.surfaces ?? {};
  const accent = wp.theme?.accent || '#8C5B32';
  const { backdrop, heroProp, groundStyle } = resolveSceneAssets(wp, t);
  const shotSpec = getShotAssetSpecifications(t);
  const hasScriptedGenericHero = Boolean(shotSpec?.objects?.length) && !inferHeroPropFromAssets(shotSpec);
  const isFlat = groundStyle !== 'fairway' && groundStyle !== 'street';

  const isHarbor = backdrop === 'harbor' || groundStyle === 'dock';
  const geo = useMemo(() => {
    const g = isHarbor
      ? new THREE.PlaneGeometry(42, 18, 16, 12)
      : new THREE.PlaneGeometry(110, 110, 48, 48);
    g.rotateX(-Math.PI / 2);
    if (isHarbor) {
      // Shift dock plane so back edge stops cleanly at the pier wall (z = -4.2)
      g.translate(0, 0, 4.8);
    }
    const p = g.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < p.count; i++) {
      p.setY(i, isFlat ? 0 : groundY(p.getX(i), p.getZ(i)));
    }
    g.computeVertexNormals();
    return g;
  }, [isFlat, isHarbor]);
  const groundTex = useMemo(() => groundTexFor(groundStyle), [groundStyle]);
  const isRevealed = t >= T.smashed;
  const hitGlow = clamp(1 - (t - T.smashed) / 0.25);
  const groundTint = groundStyle === 'fairway'
    ? (surf.grassTint || '#6F9D4B')
    : (surf.pad || padColorFor(groundStyle));
  const isGolfBall = heroProp === 'dented_golf_ball';

  return (
    <group position={GOLF_POS}>
      <mesh geometry={geo} receiveShadow>
        <meshStandardMaterial map={groundTex} color={groundTint} roughness={groundStyle === 'asphalt' ? 0.94 : 0.88} />
      </mesh>
      {/* Golf staging pads are only valid for the original golf-ball episode. */}
      {isGolfBall && (
        <mesh position={[0.25, 0.015, -0.35]} receiveShadow>
          <cylinderGeometry args={[2.1, 2.2, 0.03, 40]} />
          <meshStandardMaterial color={padColorFor(groundStyle, surf.pad)} roughness={0.85} />
        </mesh>
      )}
      {isGolfBall && (
        <mesh position={[TEE_BALL_POS[0], 0.07, TEE_BALL_POS[2]]} castShadow receiveShadow>
          <cylinderGeometry args={[0.38, 0.42, 0.14, 24]} />
          <meshStandardMaterial color="#343C4A" roughness={0.45} metalness={0.35} />
        </mesh>
      )}
      {!hasScriptedGenericHero && (
        <group position={[TEE_BALL_POS[0], isGolfBall ? 0 : 0.14, TEE_BALL_POS[2]]}>
          <EpisodeProp
            id={heroProp}
            variant={isRevealed ? 'fix' : 'rival'}
            t={t}
            scale={isGolfBall ? 1 : 1.05}
            mode="stage"
            accent={accent}
          />
        </group>
      )}
      {/* Impact / reveal flash lines right on T.smashed */}
      {t >= T.smashed && t < T.smashed + 0.25 && (
        <group position={[TEE_BALL_POS[0], isGolfBall ? TEE_BALL_POS[1] : 0.46, TEE_BALL_POS[2]]}>
          {[0, 1, 2, 3, 4, 5].map((i) => {
            const ang = (i / 6) * Math.PI * 2 + 0.3;
            const r = 0.2 + (1 - hitGlow) * 0.22;
            return (
              <mesh key={i} position={[Math.cos(ang) * r, Math.sin(ang) * r, 0.05]} rotation={[0, 0, ang]}>
                <boxGeometry args={[0.16, 0.025, 0.01]} />
                <meshBasicMaterial color="#FFF3B0" transparent opacity={hitGlow} toneMapped={false} />
              </mesh>
            );
          })}
        </group>
      )}
      {/* Generated in-world signboards are intentionally not rendered. */}
      {/* Rich theme-matched background buildings/props */}
      <BackdropScenery mode={backdrop} accent={accent} t={t} spec={getShotAssetSpecifications(t)?.background} />
      {/* Dynamic foreground/midground framing props matched to groundStyle */}
      <StageFraming style={groundStyle} accent={accent} />
    </group>
  );
};

// ---------------------------------------------------------------- Set B: Dynamic Stress-Test Lab (S3, S4)
const WindTunnelSet: React.FC<{ t: number }> = ({ t }) => {
  const wp = readWorldProps();
  const surf = wp.theme?.surfaces ?? {};
  const accent = wp.theme?.accent || '#FFB347';
  const { heroProp, stressFx } = resolveSceneAssets(wp, t);
  const shotSpec = getShotAssetSpecifications(t);
  const hasScriptedGenericHero = Boolean(shotSpec?.objects?.length) && !inferHeroPropFromAssets(shotSpec);
  const lc = LAB_COLORS[stressFx];
  const n = shotNo(t);
  const isFix = n === 4;
  const isGolfBall = heroProp === 'dented_golf_ball';

  return (
    <group position={TUNNEL_POS}>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]} receiveShadow>
        <planeGeometry args={[26, 20]} />
        <meshStandardMaterial color={surf.tunnelFloor || '#1C1938'} roughness={0.35} metalness={0.18} />
      </mesh>
      <mesh position={[0, 3.2, -3.2]} receiveShadow>
        <planeGeometry args={[22, 8]} />
        <meshStandardMaterial color={surf.tunnelWall || '#23204A'} roughness={0.78} />
      </mesh>
      {/* Background lab shelves & overhead duct for lived-in depth */}
      <mesh position={[0, 3.55, -2.5]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.24, 0.24, 14, 12]} /><meshStandardMaterial color="#3A405A" roughness={0.45} metalness={0.55} /></mesh>
      <group position={[-2.2, 0, -2.8]}>
        <mesh position={[0, 1.3, 0]}><boxGeometry args={[1.1, 2.6, 0.5]} /><meshStandardMaterial color="#272D45" roughness={0.65} /></mesh>
        <mesh position={[0, 2.2, 0.28]}><boxGeometry args={[0.7, 0.35, 0.08]} /><meshBasicMaterial color={lc.intake} /></mesh>
        <mesh position={[0, 1.5, 0.28]}><boxGeometry args={[0.55, 0.4, 0.08]} /><meshStandardMaterial color="#D98A36" roughness={0.6} /></mesh>
      </group>
      <group position={[2.25, 0, -2.8]}>
        <mesh position={[0, 1.3, 0]}><boxGeometry args={[1.1, 2.6, 0.5]} /><meshStandardMaterial color="#272D45" roughness={0.65} /></mesh>
        <mesh position={[0, 2.2, 0.28]}><boxGeometry args={[0.7, 0.35, 0.08]} /><meshBasicMaterial color={isFix ? lc.fix : lc.rival} /></mesh>
        <mesh position={[0, 1.5, 0.28]}><boxGeometry args={[0.55, 0.4, 0.08]} /><meshStandardMaterial color="#586684" roughness={0.6} /></mesh>
      </group>
      {/* Glossy dark bench */}
      <mesh position={[0.15, 0.48, -0.25]} castShadow receiveShadow>
        <boxGeometry args={[4.4, 0.96, 1.35]} />
        <meshStandardMaterial color={surf.bench || '#2A2648'} roughness={0.3} metalness={0.25} />
      </mesh>
      {/* No floating lab labels; show the physical mechanism instead. */}
      {/* Dynamic emitter ring tinted to match stress test physics */}
      <group position={[-1.45, 1.32, -0.25]} rotation={[0, Math.PI / 2, 0]}>
        <mesh castShadow>
          <torusGeometry args={[0.58, 0.075, 18, 42]} />
          <meshStandardMaterial color="#374368" roughness={0.35} metalness={0.6} />
        </mesh>
        <mesh>
          <torusGeometry args={[0.5, 0.032, 12, 36]} />
          <meshBasicMaterial color={lc.intake} toneMapped={false} />
        </mesh>
      </group>
      {/* Pedestal + dynamic hero test specimen (Rival flaw in S3, Kiggy fix in S4) */}
      {isGolfBall ? (
        <mesh position={[0, 1.05, -0.25]} castShadow>
          <cylinderGeometry args={[0.04, 0.07, 0.25, 14]} />
          <meshStandardMaterial color="#8F9BB8" roughness={0.28} metalness={0.75} />
        </mesh>
      ) : (
        <mesh position={[0, 1.0, -0.25]} castShadow receiveShadow>
          <cylinderGeometry args={[0.52, 0.56, 0.08, 28]} />
          <meshStandardMaterial color="#3A435C" roughness={0.38} metalness={0.55} />
        </mesh>
      )}
      {!hasScriptedGenericHero && (
        <group position={[0, isGolfBall ? 1.02 : 1.04, -0.25]}>
          <EpisodeProp
            id={heroProp}
            variant={isFix ? 'fix' : 'rival'}
            t={t}
            scale={isGolfBall ? 1.28 : 1.24}
            mode="lab"
            accent={accent}
          />
        </group>
      )}
      {/* Dynamic physics test visualizer (airflow / load / wave / electric / vibration / visibility) */}
      <StressTestFx fx={stressFx} isFix={isFix} t={t} />
    </group>
  );
};

// ---------------------------------------------------------------- Set C: Workshop Trophy Shelf (S5 + prev + next tease)
const WorkshopSet: React.FC<{ t: number }> = ({ t }) => {
  const wp = readWorldProps();
  const surf = wp.theme?.surfaces ?? {};
  const accent = wp.theme?.accent || '#E06D22';
  const { heroProp, nextProp, previousProp } = resolveSceneAssets(wp, t);
  const shotSpec = getShotAssetSpecifications(t);
  const hasScriptedGenericHero = Boolean(shotSpec?.objects?.length) && !inferHeroPropFromAssets(shotSpec);
  const wood = useMemo(() => woodTex(), []);

  return (
    <group position={SHOP_POS}>
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[24, 20]} />
        <meshStandardMaterial color={surf.shopFloor || '#251A28'} roughness={0.55} />
      </mesh>
      <mesh position={[0, 3.0, -2.1]} receiveShadow>
        <planeGeometry args={[18, 7]} />
        <meshStandardMaterial color={surf.shopWall || '#342636'} roughness={0.8} />
      </mesh>
      {/* Back wall tool pegboard & shelves */}
      <mesh position={[-1.4, 2.2, -2.02]}><boxGeometry args={[1.6, 1.1, 0.08]} /><meshStandardMaterial color="#5A4535" roughness={0.8} /></mesh>
      <mesh position={[1.9, 2.15, -2.0]}><boxGeometry args={[1.3, 0.1, 0.4]} /><meshStandardMaterial color="#6D4529" roughness={0.75} /></mesh>
      {previousProp ? (
        <group position={[1.7, 2.2, -1.96]}>
          <EpisodeProp id={previousProp} variant="fix" scale={0.44} mode="trophy" accent={accent} />
        </group>
      ) : (
        <mesh position={[1.7, 2.38, -2.0]}><boxGeometry args={[0.25, 0.36, 0.25]} /><meshStandardMaterial color="#D98A36" roughness={0.55} /></mesh>
      )}
      <mesh position={[2.1, 2.42, -2.0]}><cylinderGeometry args={[0.14, 0.14, 0.44, 12]} /><meshStandardMaterial color="#5E99B8" roughness={0.4} /></mesh>
      {/* Hanging tungsten lamp */}
      <mesh position={[0.45, 2.75, 0.12]}>
        <cylinderGeometry args={[0.015, 0.015, 0.85, 8]} />
        <meshStandardMaterial color="#1E1822" roughness={0.5} />
      </mesh>
      <mesh position={[0.45, 2.34, 0.12]} castShadow>
        <coneGeometry args={[0.32, 0.22, 24, 1, true]} />
        <meshStandardMaterial color="#2C4A4F" roughness={0.45} metalness={0.35} side={THREE.DoubleSide} />
      </mesh>
      <mesh position={[0.45, 2.25, 0.12]}>
        <sphereGeometry args={[0.085, 16, 12]} />
        <meshBasicMaterial color="#FFE5A8" toneMapped={false} />
      </mesh>
      {/* Glossy walnut trophy bench */}
      <mesh position={[0.45, 0.48, -0.45]} castShadow receiveShadow>
        <boxGeometry args={[2.6, 0.96, 0.95]} />
        <meshStandardMaterial map={wood} roughness={0.3} />
      </mesh>
      {/* Current Episode Trophy (dynamic heroProp!) */}
      <group position={[0.18, 0.96, -0.42]}>
        <mesh position={[0, 0.06, 0]} castShadow><boxGeometry args={[0.38, 0.12, 0.36]} /><meshStandardMaterial color="#1E1A22" roughness={0.4} /></mesh>
        {!hasScriptedGenericHero && (
          <group position={[0, 0.12, 0]}>
            <EpisodeProp id={heroProp} variant="fix" scale={heroProp === 'dented_golf_ball' ? 0.96 : 0.56} mode="trophy" accent={accent} />
          </group>
        )}

      </group>
      {/* Next Episode Teaser Trophy (dynamic nextProp!) */}
      <group position={[0.92, 0.96, -0.42]}>
        <mesh position={[0, 0.06, 0]} castShadow><boxGeometry args={[0.46, 0.12, 0.34]} /><meshStandardMaterial color="#1E1A22" roughness={0.4} /></mesh>
        <group position={[0, 0.12, 0]}>
          <EpisodeProp id={nextProp} variant="fix" scale={nextProp === 'dented_golf_ball' ? 0.92 : 0.54} mode="trophy" accent={accent} />
        </group>

      </group>
    </group>
  );
};

const worldWoodMap = () => ct('script-env-wood', 512, 128, (g, r) => {
  g.fillStyle = '#765437';
  g.fillRect(0, 0, 512, 128);
  for (let i = 0; i < 90; i++) {
    g.strokeStyle = r() < 0.5 ? 'rgba(32,20,12,0.35)' : 'rgba(224,184,130,0.2)';
    g.lineWidth = 1 + r() * 1.5;
    const y = r() * 128;
    g.beginPath();
    g.moveTo(0, y);
    g.bezierCurveTo(150, y + (r() - 0.5) * 7, 340, y + (r() - 0.5) * 7, 512, y);
    g.stroke();
  }
});


const WeirdRulesSet: React.FC<{ t: number; base?: V3 }> = ({ t, base = GOLF_POS }) => {
  const wp = readWorldProps();
  const surf = wp.theme?.surfaces ?? {};
  const accent = wp.theme?.accent || '#8C5B32';
  const { backdrop, heroProp, groundStyle } = resolveSceneAssets(wp, t);
  const spec = getShotAssetSpecifications(t);
  const n = shotNo(t);
  const hasScriptedGenericHero = Boolean(spec?.objects?.length) && !inferHeroPropFromAssets(spec);
  const groundTex = useMemo(() => groundTexFor(groundStyle), [groundStyle]);
  const groundTint = groundStyle === 'fairway'
    ? (surf.grassTint || '#6F9D4B')
    : (surf.pad || padColorFor(groundStyle));

  return (
    <group position={base}>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.015, 0]} receiveShadow>
        <planeGeometry args={[84, 68]} />
        <meshStandardMaterial map={groundTex} color={groundTint} roughness={groundStyle === 'asphalt' ? 0.94 : 0.88} />
      </mesh>
      <BackdropScenery mode={backdrop} accent={accent} t={t} spec={spec?.background} />
      <StageFraming style={groundStyle} accent={accent} />
      {!hasScriptedGenericHero && (
        <group position={[0, 0.18, -0.35]}>
          <EpisodeProp
            id={heroProp}
            variant={n >= 4 ? 'fix' : 'rival'}
            t={t}
            scale={1.08}
            mode="stage"
            accent={accent}
          />
        </group>
      )}
    </group>
  );
};

const toStringList = (v: unknown): string[] =>
  Array.isArray(v)
    ? v.map((x) => (typeof x === 'string' ? x : String(x ?? ''))).filter(Boolean)
    : typeof v === 'string' && v.trim()
      ? [v.trim()]
      : [];

type ScriptedSceneDetailsProps = {
  t: number;
  background?: {
    description?: string;
    style?: string;
    architecture_and_landmarks?: string[];
    depth_layers_and_details?: string[];
    environmental_motion?: string[];
    dominant_colors?: string[];
  };
  objects?: Array<{ asset_id?: string; name?: string; asset_type?: string; shape_and_details?: string; geometry_and_construction?: string; colors?: string[]; scale_and_position?: string }>;
  characters?: Array<{ name_or_role?: string; appearance_and_proportions?: string; clothing_and_colors?: string; pose_and_expression?: string }>;
};

/** Additive, script-triggered scene dressing. Every animation is deterministic by video time. */
export const ScriptedSceneDetails: React.FC<ScriptedSceneDetailsProps> = ({ t, background, objects = [], characters = [] }) => {
  const text = [
    background?.description, background?.style,
    ...(background?.architecture_and_landmarks ?? []),
    ...(background?.depth_layers_and_details ?? []),
    ...(background?.environmental_motion ?? []),
    ...objects.flatMap((o) => [o.name, o.asset_type, o.shape_and_details]),
    ...characters.flatMap((c) => [c.name_or_role, c.appearance_and_proportions, c.clothing_and_colors]),
  ].filter(Boolean).join(' ').toLowerCase();
  const colors = (background?.dominant_colors ?? []).filter((c) => /^#[0-9a-f]{6}$/i.test(c));
  const winter = /snow|snowy|snowfall|snowflake|arctic|winter|ice-covered|frost/.test(text);
  const park = /park|garden|green space|public square|playground/.test(text);
  const bench = /bench|park bench/.test(text) || (park && /sitting|resting|waiting/.test(text));
  const nurse = /nurse|medic|medical staff|paramedic/.test(text);
  const snowColor = colors.find((c) => /snow|ice|winter|arctic/.test(text)) ?? '#EAF4FA';
  const primary = objects[0];
  const stoneMap = useMemo(() => surfaceTex('stone'), []);
  const metalMap = useMemo(() => surfaceTex('metal'), []);
  const propText = [primary?.name, primary?.asset_type, primary?.shape_and_details, primary?.geometry_and_construction].filter(Boolean).join(' ').toLowerCase();
  const propColor = (primary?.colors ?? []).find((c) => /^#[0-9a-f]{6}$/i.test(c)) ?? '#B47A42';
  const propPosition: [number, number, number] = [-0.15, 0.72, -1.05];
  return (
    <group>
      {winter ? (
        <group>
          {/* Thin snow cover over the ground plane; raised just enough to avoid z-fighting. */}
          <mesh position={[0, 0.028, -1]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
            <planeGeometry args={[64, 48]} />
            <meshStandardMaterial color={snowColor} roughness={0.98} />
          </mesh>
          {/* Snow banks frame the set without covering the main action. */}
          {[-1, 1].map((side) => (
            <mesh key={'snowbank-' + side} position={[side * 4.1, 0.11, -4.8]} scale={[1.8, 0.22, 1.0]} receiveShadow>
              <sphereGeometry args={[1, 18, 10]} />
              <meshStandardMaterial color={snowColor} roughness={0.96} />
            </mesh>
          ))}
          {Array.from({ length: 54 }, (_, i) => {
            const x = Math.sin(i * 17.13) * 6.2;
            const z = -10 + ((i * 7) % 15);
            const y = 1.1 + ((i * 13) % 42) / 10;
            const fall = (t * (0.55 + (i % 5) * 0.08) + i * 0.37) % 5.4;
            return (
              <mesh key={'snowfall-' + i} position={[x + Math.sin(t * 0.35 + i) * 0.12, Math.max(0.18, y - fall), z]}>
                <sphereGeometry args={[0.018 + (i % 3) * 0.008, 6, 5]} />
                <meshBasicMaterial color="#FFFFFF" transparent opacity={0.72} depthWrite={false} />
              </mesh>
            );
          })}
          {[-1, 1].map((side) => (
            <mesh key={'snow-cap-' + side} position={[side * 4.1, 0.27, -4.8]} scale={[1.78, 0.13, 0.98]}>
              <sphereGeometry args={[1, 18, 10]} />
              <meshStandardMaterial color="#FFFFFF" roughness={0.9} />
            </mesh>
          ))}
        </group>
      ) : null}
      {bench ? (
        <group position={[-2.0, 0, -2.8]} rotation={[0, 0.16, 0]}>
          {/* Recognisable wooden park bench with backrest, seat slats and metal legs. */}
          {[-0.28, -0.12, 0.04, 0.20].map((y, i) => (
            <mesh key={'bench-back-' + i} position={[0, 0.92 + y, -0.25]} castShadow>
              <boxGeometry args={[1.85, 0.11, 0.075]} />
              <meshStandardMaterial color={i % 2 ? '#805331' : '#A16B3D'} roughness={0.82} />
            </mesh>
          ))}
          {[-0.25, -0.08, 0.09, 0.26].map((z, i) => (
            <mesh key={'bench-seat-' + i} position={[0, 0.52, z]} castShadow receiveShadow>
              <boxGeometry args={[1.85, 0.09, 0.13]} />
              <meshStandardMaterial color={i % 2 ? '#8A5A34' : '#B17A48'} roughness={0.82} />
            </mesh>
          ))}
          {[-0.72, 0.72].map((x) => (
            <group key={'bench-leg-' + x} position={[x, 0.28, 0]}>
              <mesh position={[0, 0.16, 0]} castShadow><boxGeometry args={[0.09, 0.55, 0.62]} /><meshStandardMaterial color="#424B55" metalness={0.58} roughness={0.5} /></mesh>
              <mesh position={[0, 0.63, -0.25]} castShadow><boxGeometry args={[0.09, 0.94, 0.08]} /><meshStandardMaterial color="#424B55" metalness={0.58} roughness={0.5} /></mesh>
            </group>
          ))}
        </group>
      ) : null}
      {nurse ? (
        <group position={[2.65, 0, -6.1]} scale={0.82}>
          {/* Small background medic silhouette; deliberately kept behind the hero. */}
          <mesh position={[0, 1.05, 0]} castShadow><capsuleGeometry args={[0.25, 0.78, 5, 10]} /><meshStandardMaterial color="#F2F4F5" roughness={0.82} /></mesh>
          <mesh position={[0, 1.12, 0.255]}><boxGeometry args={[0.09, 0.12, 0.018]} /><meshBasicMaterial color="#D94343" /></mesh>
          <mesh position={[0, 1.12, 0.268]}><boxGeometry args={[0.22, 0.045, 0.018]} /><meshBasicMaterial color="#D94343" /></mesh>
          <mesh position={[0, 1.83, 0]} castShadow><sphereGeometry args={[0.27, 18, 14]} /><meshStandardMaterial color="#C98F70" roughness={0.8} /></mesh>
          <mesh position={[0, 2.08, 0]} castShadow><cylinderGeometry args={[0.29, 0.29, 0.12, 18]} /><meshStandardMaterial color="#F6F7F8" roughness={0.72} /></mesh>
          <mesh position={[0, 2.16, 0]}><boxGeometry args={[0.13, 0.035, 0.035]} /><meshBasicMaterial color="#D94343" /></mesh>
          <mesh position={[0, 0.38, 0]}><capsuleGeometry args={[0.075, 0.55, 4, 8]} /><meshStandardMaterial color="#283B50" roughness={0.9} /></mesh>
          {[-0.12, 0.12].map((x) => <mesh key={x} position={[x, 0.12, 0]}><boxGeometry args={[0.11, 0.12, 0.2]} /><meshStandardMaterial color="#202832" roughness={0.9} /></mesh>)}
        </group>
      ) : null}
      {primary ? (
        <group position={propPosition} scale={0.82}>
          {/lantern|lamp|torch/.test(propText) ? (
            <group>
              <mesh position={[0, 0.35, 0]} castShadow><boxGeometry args={[0.58, 0.68, 0.42]} /><meshStandardMaterial color="#5A4938" metalness={0.68} roughness={0.42} /></mesh>
              <mesh position={[0, 0.35, 0.23]}><boxGeometry args={[0.39, 0.48, 0.018]} /><meshStandardMaterial color="#FFD58A" emissive="#FF9B38" emissiveIntensity={0.75} transparent opacity={0.72} /></mesh>
              <mesh position={[0, 0.78, 0]}><cylinderGeometry args={[0.18, 0.25, 0.12, 12]} /><meshStandardMaterial color="#4B3C31" metalness={0.72} roughness={0.38} /></mesh>
              <mesh position={[0, 0.93, 0]}><torusGeometry args={[0.19, 0.035, 8, 16, Math.PI]} /><meshStandardMaterial color="#4B3C31" metalness={0.72} roughness={0.38} /></mesh>
              <pointLight position={[0, 0.35, 0.45]} color="#FFB65C" intensity={0.55} distance={2.2} />
            </group>
          ) : /bell|doorbell/.test(propText) ? (
            <group>
              <mesh position={[0, 0.34, 0]} castShadow><cylinderGeometry args={[0.12, 0.38, 0.55, 24, 1, false]} /><meshStandardMaterial color="#B87935" metalness={0.78} roughness={0.28} /></mesh>
              <mesh position={[0, 0.65, 0]}><sphereGeometry args={[0.12, 16, 12]} /><meshStandardMaterial color="#D8A24E" metalness={0.72} roughness={0.26} /></mesh>
              <mesh position={[0, 0.03, 0]}><sphereGeometry args={[0.07, 12, 10]} /><meshStandardMaterial color="#3D3025" metalness={0.65} roughness={0.4} /></mesh>
            </group>
          ) : /umbrella/.test(propText) ? (
            <group>
              <mesh position={[0, 0.66, 0]} rotation={[Math.PI, 0, 0]} castShadow><coneGeometry args={[0.72, 0.42, 12, 1, true]} /><meshStandardMaterial color={propColor} side={THREE.DoubleSide} roughness={0.7} /></mesh>
              <mesh position={[0, 0.27, 0]}><cylinderGeometry args={[0.025, 0.025, 0.82, 8]} /><meshStandardMaterial color="#49372A" roughness={0.72} /></mesh>
              <mesh position={[0.04, -0.12, 0]}><torusGeometry args={[0.09, 0.025, 8, 12, Math.PI]} /><meshStandardMaterial color="#49372A" roughness={0.72} /></mesh>
            </group>
          ) : /mirror|glass panel|reflective/.test(propText) ? (
            <group>
              <mesh position={[0, 0.45, -0.04]} castShadow><boxGeometry args={[0.78, 1.05, 0.12]} /><meshStandardMaterial color="#765039" roughness={0.68} /></mesh>
              <mesh position={[0, 0.45, 0.035]}><boxGeometry args={[0.62, 0.87, 0.025]} /><meshStandardMaterial color="#9CC8D8" metalness={0.82} roughness={0.16} /></mesh>
              <mesh position={[0, 0.45, 0.055]}><boxGeometry args={[0.045, 0.72, 0.01]} /><meshBasicMaterial color="#DDF5FF" transparent opacity={0.38} /></mesh>
            </group>
          ) : /book|receipt|paper|letter|document/.test(propText) ? (
            <group rotation={[0.08, -0.16, -0.12]}>
              <mesh position={[0, 0.06, 0]} castShadow><boxGeometry args={[0.68, 0.9, 0.1]} /><meshStandardMaterial color={/book/.test(propText) ? '#75472F' : '#E8E0CB'} roughness={0.88} /></mesh>
              <mesh position={[0, 0.06, 0.058]}><boxGeometry args={[0.58, 0.8, 0.018]} /><meshStandardMaterial color="#F4EEDC" roughness={0.92} /></mesh>
              {[-0.22, -0.08, 0.06, 0.2].map((y) => <mesh key={y} position={[0, y + 0.06, 0.072]}><boxGeometry args={[0.4, 0.012, 0.008]} /><meshBasicMaterial color="#776E60" /></mesh>)}
            </group>
          ) : /pepper shaker|shaker|salt cellar/.test(propText) ? (
            <group>
              <mesh position={[0, 0.32, 0]} castShadow><cylinderGeometry args={[0.22, 0.28, 0.62, 20]} /><meshStandardMaterial color="#AAB2B8" metalness={0.82} roughness={0.3} /></mesh>
              <mesh position={[0, 0.68, 0]}><cylinderGeometry args={[0.2, 0.2, 0.1, 20]} /><meshStandardMaterial color="#59636C" metalness={0.84} roughness={0.28} /></mesh>
              {Array.from({ length: 7 }, (_, i) => <mesh key={i} position={[(i % 3 - 1) * 0.075, 0.74, (Math.floor(i / 3) - 1) * 0.07]}><sphereGeometry args={[0.014, 6, 5]} /><meshBasicMaterial color="#1D1A18" /></mesh>)}
            </group>
          ) : /ruler|measuring stick|yardstick/.test(propText) ? (
            <group rotation={[0, 0, -0.12]}>
              <mesh position={[-0.2, 0.12, 0]} castShadow><boxGeometry args={[0.78, 0.1, 0.14]} /><meshStandardMaterial color="#B88A4F" roughness={0.82} /></mesh>
              <mesh position={[0.42, 0.12, 0]} castShadow><boxGeometry args={[0.42, 0.1, 0.14]} /><meshStandardMaterial color="#C79B5E" roughness={0.82} /></mesh>
              <mesh position={[0.2, 0.18, 0.08]}><cylinderGeometry args={[0.045, 0.045, 0.025, 12]} /><meshStandardMaterial color="#B6BEC6" metalness={0.82} roughness={0.26} /></mesh>
              {Array.from({ length: 8 }, (_, i) => <mesh key={i} position={[-0.48 + i * 0.13, 0.18, 0.076]}><boxGeometry args={[0.012, 0.035 + (i % 2) * 0.02, 0.008]} /><meshBasicMaterial color="#43362A" /></mesh>)}
            </group>
          ) : /coin|token|medallion/.test(propText) ? (
            <group rotation={[0.12, 0.2, 0.18]}>
              <mesh castShadow><cylinderGeometry args={[0.38, 0.38, 0.095, 32]} /><meshStandardMaterial color={propColor} metalness={0.82} roughness={0.26} /></mesh>
              <mesh position={[0, 0.055, 0]}><torusGeometry args={[0.27, 0.018, 8, 32]} /><meshStandardMaterial color="#F4D58B" metalness={0.8} roughness={0.24} /></mesh>
            </group>
          ) : /boot|shoe|footwear/.test(propText) ? (
            <group rotation={[0, 0, -0.08]}>
              <mesh position={[0, 0.22, 0]} castShadow><boxGeometry args={[0.34, 0.58, 0.32]} /><meshStandardMaterial color={propColor} roughness={0.82} /></mesh>
              <mesh position={[0.17, -0.08, 0.12]} castShadow><boxGeometry args={[0.62, 0.18, 0.42]} /><meshStandardMaterial color="#302B28" roughness={0.92} /></mesh>
            </group>
          ) : /bus|vehicle|van/.test(propText) ? (
            <group>
              <mesh position={[0, 0.32, 0]} castShadow><boxGeometry args={[1.15, 0.55, 0.5]} /><meshStandardMaterial color={propColor} roughness={0.62} /></mesh>
              {[-0.34, 0.34].map((x) => <mesh key={x} position={[x, 0.1, 0.27]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.12, 0.12, 0.08, 16]} /><meshStandardMaterial color="#252A30" roughness={0.92} /></mesh>)}
              {[-0.34, 0.34].map((x) => <mesh key={'window-' + x} position={[x, 0.43, 0.258]}><boxGeometry args={[0.24, 0.19, 0.018]} /><meshStandardMaterial color="#9CC8D8" metalness={0.35} roughness={0.2} /></mesh>)}
            </group>
          ) : /elevator|lift|shaft|cabin/.test(propText) ? (
            <group>
              {/* Open elevator car with a deep cabin floor, structural corner posts, split doors and suspension cables. */}
              <mesh position={[0, 0.06, 0]} castShadow receiveShadow><boxGeometry args={[1.72, 0.16, 1.42]} /><meshStandardMaterial map={metalMap} color="#596674" metalness={0.72} roughness={0.38} /></mesh>
              <mesh position={[0, 0.16, 0]}><boxGeometry args={[1.48, 0.045, 1.18]} /><meshStandardMaterial color="#343D47" metalness={0.45} roughness={0.62} /></mesh>
              {[-0.78, 0.78].map((x) => [-0.62, 0.62].map((z) => <mesh key={x + ':' + z} position={[x, 0.86, z]} castShadow><boxGeometry args={[0.11, 1.52, 0.11]} /><meshStandardMaterial map={metalMap} color="#8D9BA7" metalness={0.76} roughness={0.32} /></mesh>))}
              {[-0.7, 0.7].map((x) => <mesh key={'top-' + x} position={[x, 1.62, 0]} castShadow><boxGeometry args={[0.12, 0.12, 1.38]} /><meshStandardMaterial map={metalMap} color="#AAB5BE" metalness={0.76} roughness={0.32} /></mesh>)}
              {[-0.58, 0, 0.58].map((z) => <mesh key={'rear-' + z} position={[0, 0.92, z]} castShadow><boxGeometry args={[1.45, 0.1, 0.09]} /><meshStandardMaterial map={metalMap} color="#778693" metalness={0.68} roughness={0.4} /></mesh>)}
              <mesh position={[-0.34, 0.84, 0.64]} castShadow><boxGeometry args={[0.62, 1.36, 0.055]} /><meshStandardMaterial map={metalMap} color="#A9B6C0" metalness={0.74} roughness={0.28} /></mesh>
              <mesh position={[0.34, 0.84, 0.64]} castShadow><boxGeometry args={[0.62, 1.36, 0.055]} /><meshStandardMaterial map={metalMap} color="#7D8B98" metalness={0.74} roughness={0.3} /></mesh>
              <mesh position={[0, 1.72, 0]} castShadow><boxGeometry args={[1.84, 0.12, 1.5]} /><meshStandardMaterial map={metalMap} color="#687783" metalness={0.72} roughness={0.36} /></mesh>
              {[-0.55, 0.55].map((x) => [-0.42, 0.42].map((z) => <mesh key={'cable-' + x + ':' + z} position={[x, 2.35, z]}><cylinderGeometry args={[0.025, 0.025, 1.18, 8]} /><meshStandardMaterial color="#252D35" metalness={0.88} roughness={0.24} /></mesh>))}
              <mesh position={[0, 2.98, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.24, 0.055, 10, 24]} /><meshStandardMaterial color="#D3A85C" metalness={0.86} roughness={0.22} /></mesh>
            </group>
          ) : /counterweight|concrete slab|concrete block/.test(propText) ? (
            <group>
              <mesh position={[0, 0.38, 0]} castShadow receiveShadow><boxGeometry args={[1.08, 0.72, 0.58]} /><meshStandardMaterial map={stoneMap} color="#8B8D89" bumpMap={stoneMap} bumpScale={0.055} roughness={0.96} /></mesh>
              {[-0.28, 0.28].map((x) => <group key={x} position={[x, 0.78, 0]}><mesh position={[0, 0.12, 0]}><torusGeometry args={[0.105, 0.026, 8, 14]} /><meshStandardMaterial color="#4B555D" metalness={0.78} roughness={0.32} /></mesh><mesh position={[0, 0.035, 0]}><cylinderGeometry args={[0.035, 0.035, 0.18, 8]} /><meshStandardMaterial color="#4B555D" metalness={0.8} roughness={0.3} /></mesh></group>)}
            </group>
          ) : /motor|winch|hoist|winding drum/.test(propText) ? (
            <group>
              <mesh position={[0, 0.48, 0]} rotation={[0, 0, Math.PI / 2]} castShadow><cylinderGeometry args={[0.48, 0.48, 0.92, 28]} /><meshStandardMaterial map={metalMap} color="#34495A" metalness={0.76} roughness={0.34} /></mesh>
              <mesh position={[0, 0.48, 0]} rotation={[0, 0, Math.PI / 2]}><torusGeometry args={[0.42, 0.055, 10, 28]} /><meshStandardMaterial color="#C4A36A" metalness={0.86} roughness={0.22} /></mesh>
              {[-0.62, 0.62].map((x) => <mesh key={x} position={[x, 0.48, 0]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.28, 0.28, 0.12, 24]} /><meshStandardMaterial color="#26323D" metalness={0.78} roughness={0.3} /></mesh>)}
              <mesh position={[0, 0.1, 0]} castShadow><boxGeometry args={[1.55, 0.18, 0.82]} /><meshStandardMaterial color="#242D36" metalness={0.62} roughness={0.42} /></mesh>
            </group>
          ) : /lighthouse|tower/.test(propText) ? (
            <group>
              <mesh position={[0, 0.55, 0]} castShadow><cylinderGeometry args={[0.23, 0.38, 1.1, 12]} /><meshStandardMaterial color="#E8E0D0" roughness={0.9} /></mesh>
              {[-0.18, 0.2].map((y) => <mesh key={y} position={[0, 0.55 + y, 0]}><cylinderGeometry args={[0.3 - Math.abs(y) * 0.08, 0.3 - Math.abs(y) * 0.08, 0.16, 12]} /><meshStandardMaterial color={propColor} roughness={0.8} /></mesh>)}
              <mesh position={[0, 1.18, 0]}><cylinderGeometry args={[0.19, 0.19, 0.18, 12]} /><meshStandardMaterial color="#4B5965" metalness={0.45} roughness={0.35} /></mesh>
              <pointLight position={[0, 1.18, 0.2]} color="#FFE5A0" intensity={0.3} distance={1.4} />
            </group>
          ) : (
            <group>
              <mesh castShadow><dodecahedronGeometry args={[0.42, 1]} /><meshStandardMaterial color={propColor} roughness={0.62} metalness={0.22} /></mesh>
              <mesh position={[0, 0.38, 0]}><torusGeometry args={[0.24, 0.035, 8, 20]} /><meshStandardMaterial color="#D8DCE2" metalness={0.62} roughness={0.34} /></mesh>
            </group>
          )}
        </group>
      ) : null}
    </group>
  );
};

const ScriptEnvironmentDetails: React.FC<{ t: number; blenderAssetIds?: string[] }> = ({ t, blenderAssetIds = [] }) => {
  const shotAssets = getShotAssetSpecifications(t);
  const spec = shotAssets?.background;
  const blenderIds = new Set(blenderAssetIds);
  const scriptObjects = (shotAssets?.objects ?? []).filter((item) => !item.asset_id || !blenderIds.has(item.asset_id));
  const envMotion = toStringList(spec?.environmental_motion);
  const description = [
    spec?.description, spec?.style, ...toStringList(spec?.architecture_and_landmarks),
    ...toStringList(spec?.depth_layers_and_details), ...envMotion,
    ...toStringList(spec?.materials_and_textures),
  ].filter(Boolean).join(' ').toLowerCase();
  const motionText = envMotion.join(' ').toLowerCase();
  const windStrength = /storm|strong gust|high wind/.test(motionText) ? 0.095 : /wind|breeze|sway/.test(motionText) ? 0.055 : 0.025;
  const grass = /grass|meadow|field|lawn|fairway|prairie|garden/.test(description);
  const road = /road|street|highway|motorway|race track/.test(description);
  const traffic = road && /traffic|vehicle|car|truck|bus/.test(description + ' ' + motionText);
  const smoke = /smoke|steam|chimney|exhaust|boiler/.test(description + ' ' + motionText);
  const n = shotNo(t);
  const base = sceneBaseForShot(t);
  const colors = toStringList(spec?.dominant_colors).filter((v) => /^#[0-9a-f]{6}$/i.test(v.trim()));
  const wall = colors[0] ?? '#68798A';
  const trim = colors[1] ?? '#C6A477';
  const accent = colors[2] ?? '#557C70';
  const urban = /building|tower|city|warehouse|factory|hangar|house|street|bridge|station|school|classroom|office|shop|store|restaurant|cafe|library|theater|theatre|cinema|market|hospital|hallway|platform|apartment|bedroom|kitchen|museum/.test(description);
  const foliage = /tree|forest|foliage|leaf|leaves|garden|park|woodland|bush|plant|orchard|jungle|vine/.test(description);
  const rock = /rock|stone|cliff|boulder|mountain|rubble|canyon/.test(description);
  const glass = /glass|mirror|window|glazed|transparent/.test(description);
  const industrial = /machine|factory|industrial|pipe|pipeline|crane|steel|workshop|engine/.test(description);
  const elevator = /elevator|lift|shaft|hoist|counterweight/.test(description);
  const water = /water|ocean|sea|river|lake|harbor|harbour|wave|dock|canal/.test(description);
  const stoneMap = useMemo(() => surfaceTex('stone'), []);
  const metalMap = useMemo(() => surfaceTex('metal'), []);
  const glassMap = useMemo(() => surfaceTex('glass'), []);
  const inferredGround = inferGroundStyleFromAssets(shotAssets);
  const validGround = new Set<GroundStyle>(['fairway', 'asphalt', 'dock', 'runway', 'plaza', 'cobble', 'street']);
  const groundStyle: GroundStyle = inferredGround && validGround.has(inferredGround as GroundStyle)
    ? inferredGround as GroundStyle
    : (/water|ocean|sea|river|harbor|harbour|dock/.test(description) ? 'dock' : 'plaza');
  const groundTexture = useMemo(() => groundTexFor(groundStyle), [groundStyle]);
  const groundTint = groundStyle === 'fairway' ? '#668C4B'
    : groundStyle === 'dock' ? '#76563B'
    : groundStyle === 'runway' ? '#747A82'
    : groundStyle === 'asphalt' ? '#343942'
    : groundStyle === 'street' ? '#958A78'
    : groundStyle === 'cobble' ? '#6B665D' : '#777F89';
  const groundGeometry = useMemo(() => {
    const geometry = new THREE.PlaneGeometry(76, 76, 40, 40);
    geometry.rotateX(-Math.PI / 2);
    const positions = geometry.attributes.position as THREE.BufferAttribute;
    for (let index = 0; index < positions.count; index++) {
      positions.setY(index, groundY(positions.getX(index), positions.getZ(index)));
    }
    geometry.computeVertexNormals();
    return geometry;
  }, []);
  return (
    <group position={base}>
      <mesh geometry={groundGeometry} position={[0, -0.045, 0]} receiveShadow>
        <meshStandardMaterial map={groundTexture} color={groundTint} roughness={groundStyle === 'dock' ? 0.78 : 0.94} />
      </mesh>
      <ScriptedSceneDetails t={t} background={spec} objects={scriptObjects} characters={shotAssets?.characters} />
      {/* Build real shaft architecture for elevator stories; do not substitute signage or generic backdrops. */}
      {elevator && (
        <group>
          {[-1.35, 1.35].map((x) => <group key={'lift-guide-' + x} position={[x, 2.8, -8.8]}>
            <mesh castShadow><boxGeometry args={[0.16, 5.6, 0.18]} /><meshStandardMaterial map={metalMap} color="#586A78" metalness={0.72} roughness={0.38} /></mesh>
            {[-2.1, -0.7, 0.7, 2.1].map((y) => <mesh key={y} position={[0, y, 0.12]}><boxGeometry args={[0.34, 0.09, 0.12]} /><meshStandardMaterial color="#A5B0B8" metalness={0.7} roughness={0.4} /></mesh>)}
          </group>)}
          {[-1.1, 1.1].map((x) => <mesh key={'lift-cable-' + x} position={[x, 4.3, -8.55]}><cylinderGeometry args={[0.035, 0.035, 8.2, 8]} /><meshStandardMaterial color="#242B32" metalness={0.9} roughness={0.22} /></mesh>)}
          <mesh position={[0, 5.25, -8.7]} castShadow><boxGeometry args={[3.5, 0.34, 0.48]} /><meshStandardMaterial map={metalMap} color="#384B59" metalness={0.72} roughness={0.36} /></mesh>
          <mesh position={[0, 5.48, -8.7]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.72, 0.12, 12, 28]} /><meshStandardMaterial color="#C6A66B" metalness={0.86} roughness={0.22} /></mesh>
        </group>
      )}
      {urban && [-1, 0, 1].map((i) => {
        const h = 3.2 + ((i + 1) % 3) * 1.35;
        const w = 2.2 + (i === 0 ? 0.5 : 0);
        const x = i * 4.2 - 0.5;
        return (
          <group key={'asset-building-' + i} position={[x, 0, -13 - Math.abs(i) * 1.8]}>
            <mesh position={[0, 0.14, 0]} receiveShadow>
              <boxGeometry args={[w + 0.18, 0.28, 1.42]} />
              <meshStandardMaterial color="#4A4E57" roughness={0.94} map={stoneMap} />
            </mesh>
            <mesh position={[0, h / 2, 0]} castShadow receiveShadow>
              <boxGeometry args={[w, h, 1.25]} />
              <meshStandardMaterial color={wall} roughness={0.86} map={stoneMap} bumpMap={stoneMap} bumpScale={0.025} />
            </mesh>
            {Array.from({ length: Math.max(2, Math.floor(h / 0.85)) }, (_, row) =>
              [-1, 0, 1].map((col) => (
                <group key={row + '-' + col} position={[col * w * 0.28, 0.65 + row * 0.72, 0.635]}>
                  <mesh>
                    <boxGeometry args={[0.34, 0.42, 0.03]} />
                    <meshStandardMaterial color="#2D333D" roughness={0.62} metalness={0.25} />
                  </mesh>
                  <mesh position={[0, 0, 0.012]}>
                    <boxGeometry args={[0.27, 0.35, 0.02]} />
                    <meshStandardMaterial map={glassMap} color="#8ABBD6" roughness={0.14} metalness={0.22} />
                  </mesh>
                </group>
              ))
            )}
            <mesh position={[0, h + 0.08, 0]}><boxGeometry args={[w + 0.18, 0.16, 1.4]} /><meshStandardMaterial map={metalMap} color={trim} roughness={0.5} metalness={0.35} /></mesh>
          </group>
        );
      })}
      {foliage && [-1, 0, 1].map((i) => (
        <group key={'asset-tree-' + i} position={[i * 4.4 - 3.4, 0, -7.8 - Math.abs(i) * 2.4]} rotation={[0, 0, Math.sin(t * 1.35 + i * 1.7) * windStrength]}>
          <mesh position={[0, 1.05, 0]} castShadow><cylinderGeometry args={[0.12, 0.2, 2.1, 8]} /><meshStandardMaterial color="#65452F" roughness={0.96} map={worldWoodMap()} /></mesh>
          {[0, 1, 2].map((k) => (
            <mesh key={k} position={[(k - 1) * 0.36, 2.05 + (k % 2) * 0.32, 0]} castShadow>
              <icosahedronGeometry args={[0.72 + (k % 2) * 0.12, 1]} />
              <meshStandardMaterial color={accent} roughness={0.9} />
            </mesh>
          ))}
        </group>
      ))}
      {rock && [-1, 0, 1].map((i) => (
        <mesh key={'asset-rock-' + i} position={[i * 3.2 - 2.8, 0.28 + Math.abs(i) * 0.06, -4.2 - Math.abs(i) * 0.7]} rotation={[0.2 * i, 0.35 * i, 0.18 * i]} castShadow receiveShadow>
          <dodecahedronGeometry args={[0.62 + Math.abs(i) * 0.12, 1]} />
          <meshStandardMaterial map={stoneMap} bumpMap={stoneMap} bumpScale={0.07} roughness={0.98} color="#B4AA98" />
        </mesh>
      ))}
      {industrial && [-1, 1].map((i) => (
        <group key={'asset-pipe-' + i} position={[i * 3.4, 1.0, -8.5]}>
          <mesh rotation={[0, 0, Math.PI / 2]} castShadow><cylinderGeometry args={[0.12, 0.12, 4.2, 16]} /><meshStandardMaterial map={metalMap} bumpMap={metalMap} bumpScale={0.018} roughness={0.38} metalness={0.76} /></mesh>
          {[-1.4, 0, 1.4].map((x) => <mesh key={x} position={[x, -0.12, 0]}><torusGeometry args={[0.16, 0.035, 8, 16]} /><meshStandardMaterial color={trim} metalness={0.72} roughness={0.38} /></mesh>)}
        </group>
      ))}
      {glass && (
        <group position={[0, 1.6, -9.5]}>
          <mesh castShadow><boxGeometry args={[2.7, 2.4, 0.12]} /><meshStandardMaterial map={metalMap} color={trim} metalness={0.65} roughness={0.34} /></mesh>
          <mesh position={[0, 0, 0.075]}><boxGeometry args={[2.42, 2.12, 0.035]} /><meshStandardMaterial map={glassMap} color="#8FCBE8" transparent opacity={0.68} metalness={0.2} roughness={0.1} /></mesh>
          <mesh position={[0, 0, 0.1]}><boxGeometry args={[0.035, 2.1, 0.025]} /><meshStandardMaterial color={trim} metalness={0.55} roughness={0.38} /></mesh>
        </group>
      )}
      {/* Foreground grass responds to the set's wind; it frames rather than blocks the hero. */}
      {grass && Array.from({ length: 18 }, (_, i) => {
        const side = i % 2 === 0 ? -1 : 1;
        const x = side * (2.15 + (i % 4) * 0.72);
        const z = 1.15 + Math.floor(i / 6) * 0.62;
        const h = 0.22 + (i % 3) * 0.07;
        return (
          <group key={'wind-grass-' + i} position={[x, 0.03, z]} rotation={[0, 0, Math.sin(t * 1.65 + i * 1.31) * windStrength * 1.8]}>
            <mesh position={[0, h / 2, 0]} castShadow>
              <coneGeometry args={[0.045 + (i % 2) * 0.012, h, 5]} />
              <meshStandardMaterial color={i % 3 === 0 ? accent : '#739C55'} roughness={0.94} />
            </mesh>
          </group>
        );
      })}
      {/* A single clean water surface with drifting specular highlight bands (no duplicate z-fighting strips). */}
      {water && (
        <group>
          <mesh position={[0, 0.045, -11.1]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
            <planeGeometry args={[22, 7]} />
            <meshStandardMaterial color="#2C7188" roughness={0.24} metalness={0.16} transparent opacity={0.9} />
          </mesh>
          {Array.from({ length: 8 }, (_, i) => {
            const x = Math.sin(t * 0.52 + i * 1.7) * 1.7 + (i - 3.5) * 1.65;
            const z = -13.6 + (i % 4) * 1.55;
            const length = 0.9 + (i % 3) * 0.52;
            return (
              <mesh key={'water-glint-' + i} position={[x, 0.075, z]} rotation={[-Math.PI / 2, 0, Math.sin(t * 0.28 + i) * 0.025]}>
                <planeGeometry args={[length, 0.035 + (i % 2) * 0.025]} />
                <meshBasicMaterial color="#C6F2F7" transparent opacity={0.2 + 0.16 * Math.sin(t * 0.9 + i)} />
              </mesh>
            );
          })}
        </group>
      )}
      {/* Tiny distant traffic gives roads scale and continuous life only when the script calls for it. */}
      {traffic && Array.from({ length: 2 }, (_, i) => {
        const x = ((t * 0.72 + i * 6.2) % 15) - 7.5;
        return (
          <group key={'distant-vehicle-' + i} position={[x, 0.22, -12.7]} rotation={[0, 0, 0]}>
            <mesh castShadow><boxGeometry args={[0.82, 0.24, 0.38]} /><meshStandardMaterial color={i === 0 ? '#C66B45' : '#D8DCE2'} roughness={0.48} metalness={0.18} /></mesh>
            <mesh position={[0.02, 0.16, 0]}><boxGeometry args={[0.38, 0.18, 0.32]} /><meshStandardMaterial color="#718A9A" roughness={0.22} metalness={0.12} /></mesh>
            {[-0.25, 0.25].map((wx) => (
              <mesh key={wx} position={[wx, -0.13, 0.2]} rotation={[Math.PI / 2, 0, 0]}>
                <cylinderGeometry args={[0.075, 0.075, 0.055, 10]} />
                <meshStandardMaterial color="#17191D" roughness={0.92} />
              </mesh>
            ))}
          </group>
        );
      })}
      {/* Smoke/steam rises and thins only in environments that describe a source for it. */}
      {smoke && industrial && Array.from({ length: 4 }, (_, i) => {
        const rise = (t * 0.34 + i * 0.72) % 2.8;
        return (
          <mesh key={'steam-puff-' + i} position={[2.85 + Math.sin(t * 0.55 + i) * 0.12, 2.0 + rise * 0.55, -12.2]} scale={[0.2 + rise * 0.07, 0.24 + rise * 0.08, 0.2 + rise * 0.07]}>
            <sphereGeometry args={[1, 10, 8]} />
            <meshBasicMaterial color="#D6DCE0" transparent opacity={0.17 * (1 - rise / 3)} depthWrite={false} />
          </mesh>
        );
      })}
      {/* A restrained deterministic dust layer gives distant sets scale and depth. */}
      {[0, 1, 2, 3, 4, 5].map((i) => (
        <mesh key={'asset-dust-' + i} position={[Math.sin(i * 7.3 + t * 0.22) * 5.5, 0.8 + (i % 3) * 0.7 + Math.sin(t * 0.6 + i) * 0.12, -6 - (i % 3) * 2]}>
          <sphereGeometry args={[0.018 + (i % 2) * 0.012, 6, 5]} />
          <meshBasicMaterial color="#FFF2D8" transparent opacity={0.18} />
        </mesh>
      ))}
    </group>
  );
};

const ScriptPropExtras: React.FC<{ t: number; blenderAssetIds?: string[] }> = ({ t, blenderAssetIds = [] }) => {
  const spec = getShotAssetSpecifications(t);
  const blenderIds = new Set(blenderAssetIds);
  const objects = Array.isArray(spec?.objects) ? spec.objects.filter((item) => !item.asset_id || !blenderIds.has(item.asset_id)) : [];
  const base = sceneBaseForShot(t);
  const bgPalette = toStringList(spec?.background?.dominant_colors)
    .map((c) => c.trim())
    .filter((c) => /^#[0-9a-f]{6}$/i.test(c));
  const customHero = objects.length > 0 && !inferHeroPropFromAssets(spec);
  // Known hero props use their bespoke model; unknown ones are generated from
  // the first object's physical description. Cap extras to keep frames readable.
  const extras = objects.slice(customHero ? 0 : 1, customHero ? 6 : 7);
  const glassMap = useMemo(() => surfaceTex('glass'), []);
  const stoneMap = useMemo(() => surfaceTex('stone'), []);
  const rubberMap = useMemo(() => surfaceTex('rubber'), []);
  const metalMap = useMemo(() => surfaceTex('metal'), []);
  const paintMap = useMemo(() => surfaceTex('paint'), []);
  const woodMap = useMemo(() => worldWoodMap(), []);
  return (
    <group position={base}>
      {extras.map((item, index) => {
        const words = [item.name, item.asset_type, item.shape_and_details, item.geometry_and_construction, toStringList(item.materials_and_textures).join(' '), item.animation].filter(Boolean).join(' ').toLowerCase();
        const glass = /glass|mirror|window|crystal|transparent/.test(words);
        const stone = /stone|rock|brick|concrete|masonry|clay/.test(words);
        const rubber = /rubber|tyre|tire|tread/.test(words);
        const wood = /wood|timber|plank|grain|board/.test(words);
        const metal = /metal|steel|iron|aluminium|aluminum|brass|copper|chain|gear|bolt/.test(words);
        const map = glass ? glassMap : stone ? stoneMap : rubber ? rubberMap : wood ? woodMap : metal ? metalMap : paintMap;
        const itemColors = toStringList(item.colors).map((c) => c.trim()).filter((c) => /^#[0-9a-f]{6}$/i.test(c));
        const tint = itemColors[0]
          ?? bgPalette[index % Math.max(1, bgPalette.length)]
          ?? (glass ? '#9ED4EC' : stone ? '#A69D8F' : wood ? '#8E623F' : rubber ? '#32363E' : metal ? '#96A4B4' : '#B58963');
        const shape = /sphere|ball|orb|stone sphere/.test(words) ? 'sphere'
          : /torus|ring|wheel|gear|chain link/.test(words) ? 'torus'
          : /cylinder|pipe|rod|pole|shaft|barrel/.test(words) ? 'cylinder'
          : /cone|spire|funnel/.test(words) ? 'cone'
          : /rock|boulder|irregular stone/.test(words) ? 'rock'
          : 'box';
        const side = /left|camera-left|screen-left/.test(String(item.scale_and_position || '').toLowerCase()) ? -1
          : /right|camera-right|screen-right/.test(String(item.scale_and_position || '').toLowerCase()) ? 1
          : (index % 2 === 0 ? -1 : 1);
        const z = /foreground|front/.test(String(item.scale_and_position || '').toLowerCase()) ? -2.2
          : /far background|distant|background/.test(String(item.scale_and_position || '').toLowerCase()) ? -7.2
          : -1.35 - (index % 3) * 0.85;
        const size = /large|giant|massive|oversized/.test(words) ? 0.68 : /tiny|small|miniature/.test(words) ? 0.28 : 0.42;
        const animationText = String(item.animation || item.condition_or_motion || '').toLowerCase();
        const door = /door|gate|hatch|mirror panel|opening panel/.test(words);
        const groundOffset = door ? size * 1.36
          : shape === 'sphere' || shape === 'cone' ? size
          : shape === 'torus' ? size * 0.9
          : shape === 'rock' ? size * 0.72
          : shape === 'cylinder' ? size * 0.32
          : size * 0.6;
        const hingeRight = /right hinge|hinge on the right/.test(words);
        const handleRight = /right handle|handle on the right/.test(words) ? true : /left handle|handle on the left/.test(words) ? false : !hingeRight;
        const opensInward = /inward|inside/.test(words);
        const doorAngle = door && /open|swing|rotate/.test(animationText) ? Math.sin(t * 1.2 + index) * 0.42 * (opensInward ? -1 : 1) : 0;
        const animated = /spin|rotate|swing|pendulum|sway|roll|drift|float|move|open|close/.test(animationText);
        const bob = animated && /float|hover|drift/.test(animationText) ? Math.sin(t * 1.8 + index * 1.3) * 0.045 + 0.06 : 0;
        const spin = /spin|rotate|wheel|gear/.test(words) && !door ? t * 0.42 : 0;
        const swing = /swing|pendulum|hang|chain/.test(words) && !door ? Math.sin(t * 1.45 + index) * 0.12 : 0;
        const px = customHero && index === 0 ? 0.68 : side * (1.45 + Math.floor(index / 2) * 0.68);
        const pz = customHero && index === 0 ? -0.35 : z;
        return (
          <group key={item.asset_id || 'script-extra-' + index} position={[px, 0, pz]}>
            {/* Ground contact shadow disc so every extra prop reads firmly planted. */}
            <mesh position={[0, 0.012, 0]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
              <circleGeometry args={[size * 0.95, 16]} />
              <meshBasicMaterial color="#181326" transparent opacity={0.28} depthWrite={false} />
            </mesh>
            <group position={[0, groundOffset + bob, 0]} rotation={[0, spin, swing]}>
              {door ? (
                <group>
                  {/* Framed door/panel with a real hinge pivot and a separate handle. */}
                  <mesh position={[0, 0, -size * 0.12]}><boxGeometry args={[size * 2.0, size * 2.72, size * 0.18]} /><meshStandardMaterial map={metalMap} color="#5F6B79" metalness={0.58} roughness={0.44} /></mesh>
                  <group position={[hingeRight ? size * 0.88 : -size * 0.88, 0, 0]} rotation={[0, doorAngle, 0]}>
                    <mesh position={[hingeRight ? -size * 0.88 : size * 0.88, 0, 0]} castShadow receiveShadow>
                      <boxGeometry args={[size * 1.76, size * 2.5, size * 0.13]} />
                      <meshStandardMaterial map={map} bumpMap={glass || stone || wood || metal ? map : undefined} bumpScale={glass ? 0.002 : 0.035} color={tint} roughness={glass ? 0.12 : stone ? 0.94 : 0.52} metalness={metal ? 0.58 : 0.08} transparent={glass} opacity={glass ? 0.76 : 1} />
                    </mesh>
                    <mesh position={[handleRight ? size * 0.42 : -size * 0.42, 0, size * 0.12]} castShadow>
                      <sphereGeometry args={[size * 0.085, 12, 10]} />
                      <meshStandardMaterial map={metalMap} color="#E0C58A" metalness={0.86} roughness={0.22} />
                    </mesh>
                    <mesh position={[handleRight ? size * 0.42 : -size * 0.42, 0, size * 0.2]} rotation={[Math.PI / 2, 0, 0]}>
                      <cylinderGeometry args={[size * 0.035, size * 0.035, size * 0.18, 10]} />
                      <meshStandardMaterial map={metalMap} color="#D2B57C" metalness={0.84} roughness={0.24} />
                    </mesh>
                    {[-0.82, 0, 0.82].map((y) => (
                      <mesh key={y} position={[0, y * size, size * 0.1]}>
                        <cylinderGeometry args={[size * 0.065, size * 0.065, size * 0.18, 10]} />
                        <meshStandardMaterial map={metalMap} color="#697583" metalness={0.82} roughness={0.34} />
                      </mesh>
                    ))}
                  </group>
                </group>
              ) : shape === 'sphere' ? (
                <mesh castShadow receiveShadow><sphereGeometry args={[size, 24, 18]} /><meshStandardMaterial map={map} bumpMap={stone || wood || rubber ? map : undefined} bumpScale={0.035} color={tint} roughness={glass ? 0.12 : stone ? 0.94 : 0.62} metalness={metal ? 0.68 : 0.04} transparent={glass} opacity={glass ? 0.74 : 1} /></mesh>
              ) : shape === 'torus' ? (
                <mesh castShadow><torusGeometry args={[size * 0.72, size * 0.18, 12, 24]} /><meshStandardMaterial map={map} bumpMap={metal || rubber ? map : undefined} bumpScale={0.02} color={tint} roughness={rubber ? 0.92 : 0.4} metalness={metal ? 0.78 : 0.04} /></mesh>
              ) : shape === 'cylinder' ? (
                <mesh castShadow receiveShadow rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[size * 0.32, size * 0.32, size * 2.1, 18]} /><meshStandardMaterial map={map} bumpMap={map} bumpScale={0.025} color={tint} roughness={stone ? 0.92 : 0.48} metalness={metal ? 0.72 : 0.05} /></mesh>
              ) : shape === 'cone' ? (
                <mesh castShadow receiveShadow><coneGeometry args={[size * 0.72, size * 2.0, 18]} /><meshStandardMaterial map={map} bumpMap={stone ? map : undefined} bumpScale={0.04} color={tint} roughness={0.86} metalness={metal ? 0.55 : 0.02} /></mesh>
              ) : shape === 'rock' ? (
                <mesh castShadow receiveShadow rotation={[0.1 * index, 0.2 * index, 0]}><dodecahedronGeometry args={[size, 1]} /><meshStandardMaterial map={map} bumpMap={map} bumpScale={0.07} color={tint} roughness={0.98} /></mesh>
              ) : (
                <mesh castShadow receiveShadow><boxGeometry args={[size * 1.8, size * 1.2, size * 0.8]} /><meshStandardMaterial map={map} bumpMap={stone || wood || metal ? map : undefined} bumpScale={0.03} color={tint} roughness={glass ? 0.12 : stone ? 0.95 : 0.58} metalness={metal ? 0.68 : 0.04} transparent={glass} opacity={glass ? 0.68 : 1} /></mesh>
              )}
              {metal && !door && [0, 1, 2, 3].map((bolt) => (
                <mesh key={bolt} position={[(bolt % 2 ? 1 : -1) * size * 0.62, (bolt < 2 ? 1 : -1) * size * 0.36, size * 0.42]}>
                  <sphereGeometry args={[size * 0.045, 8, 6]} />
                  <meshStandardMaterial color="#DDE3EA" metalness={0.88} roughness={0.24} />
                </mesh>
              ))}
            </group>
          </group>
        );
      })}
    </group>
  );
};

export const World: React.FC<{ t: number; cam: V3; actors: Actor[]; hideSky?: boolean; blenderAssetIds?: string[] }> = ({ t, cam, blenderAssetIds = [] }) => {
  const n = shotNo(t);
  const tod = todOf(n);
  return (
    <>
      {/* No generic sky, default sets, fallback floors, scenery packs, props or trophy placeholders.
          Only script-authored environment details and objects are allowed to enter the world. */}
      <Atmosphere t={t} cam={cam} tone={tod === 'tunnel' ? '#8CEBFF' : tod === 'shop' ? '#FFD19A' : '#FFF1C9'} />
      <ScriptEnvironmentDetails t={t} blenderAssetIds={blenderAssetIds} />
      <ScriptPropExtras t={t} blenderAssetIds={blenderAssetIds} />
    </>
  );
};
