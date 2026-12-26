// Episode 1 Trial Reel world: 3 physical sets far apart (Set A golf tee box x=0, Set B wind tunnel x=80, Set C workshop x=160).
import React, { useMemo } from 'react';
import * as THREE from 'three';
import { getInputProps } from 'remotion';
import { V3, palette, sunDir, shotNo, todOf, groundY, GOLF_POS, TUNNEL_POS, SHOP_POS, TEE_BALL_POS, TUNNEL_BALL_SMOOTH, T, clamp } from './cues';
import type { Actor } from './cast';
import { skyMaterial } from './nature';
import { ct, glowTex } from './tex2';

export type FxLight = { pos: V3; col: string; i: number };

type WorldSigns = {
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
  signs?: WorldSigns;
  theme?: { accent?: string; surfaces?: ThemeSurfaces };
};

const readWorldProps = (): WorldProps =>
  typeof getInputProps === 'function' ? (getInputProps() as WorldProps) : {};

export function fxLights(t: number): FxLight[] {
  const n = shotNo(t);
  if (n === 3 || n === 4) {
    // Cyan intake ring + subtle warm rim over wind-tunnel bench
    return [
      { pos: [TUNNEL_POS[0] - 1.55, 1.45, TUNNEL_POS[2] + 0.15], col: '#5EE8FF', i: 9.5 },
      { pos: [TUNNEL_POS[0] + 1.2, 2.35, TUNNEL_POS[2] + 0.85], col: n === 3 ? '#FF6B9C' : '#FFD470', i: 4.5 },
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

const dimpleTex = () => ct('golfDimples', 512, 256, (g) => {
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

const signTex = (bg: string, border: string, title: string, sub?: string, txtCol = '#FAF7F0') => {
  const key = `sign|${bg}|${border}|${title}|${sub || ''}|${txtCol}`;
  return ct(key, 512, 280, (g) => {
    g.fillStyle = bg;
    g.fillRect(0, 0, 512, 280);
    g.strokeStyle = border;
    g.lineWidth = 14;
    g.strokeRect(12, 12, 488, 256);
    g.fillStyle = txtCol;
    const tSize = title.length > 13 ? 38 : title.length > 10 ? 42 : 46;
    g.font = `800 ${tSize}px sans-serif`;
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.fillText(title, 256, sub ? 110 : 142);
    if (sub) {
      g.fillStyle = '#F0A830';
      const sSize = sub.length > 13 ? 32 : sub.length > 10 ? 36 : 40;
      g.font = `700 ${sSize}px sans-serif`;
      g.fillText(sub, 256, 190);
    }
  });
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

const BackdropScenery: React.FC<{ mode: string; accent: string }> = ({ mode, accent }) => {
  switch (mode) {
    case 'town':
      return (
        <group>
          <House x={-4.4} z={-11.2} w={2.8} h={2.3} wall="#E6D5BE" roof="#B8533D" rotY={0.22} />
          <House x={-0.9} z={-14.5} w={3.1} h={2.8} wall="#D3DFE8" roof="#485B73" rotY={-0.08} />
          <House x={4.3} z={-10.8} w={2.7} h={2.4} wall="#E8CFAF" roof="#8F433B" rotY={-0.25} />
          <House x={8.4} z={-15.2} w={3.4} h={3.0} wall="#DFDBD1" roof="#634B3E" rotY={-0.18} />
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
          <mesh position={[0, 1.4, -12.5]} castShadow><boxGeometry args={[22, 0.45, 2.4]} /><meshStandardMaterial color="#596270" roughness={0.78} /></mesh>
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
    case 'harbor':
      return (
        <group>
          {/* Distant sea strip + cargo ship */}
          <mesh position={[0, 0.08, -16]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[50, 14]} /><meshStandardMaterial color="#1F6280" roughness={0.3} metalness={0.2} /></mesh>
          <group position={[-4.2, 0.5, -14.5]}>
            <mesh castShadow><boxGeometry args={[5.5, 1.1, 1.8]} /><meshStandardMaterial color="#8E2D30" roughness={0.6} /></mesh>
            <mesh position={[1.8, 1.1, 0]}><boxGeometry args={[1.4, 1.3, 1.3]} /><meshStandardMaterial color="#ECEBE6" roughness={0.6} /></mesh>
            <mesh position={[-1.0, 0.9, 0]}><boxGeometry args={[1.5, 0.75, 1.2]} /><meshStandardMaterial color="#D98A36" roughness={0.7} /></mesh>
            <mesh position={[0.4, 0.9, 0]}><boxGeometry args={[1.1, 0.75, 1.2]} /><meshStandardMaterial color="#2C6B8A" roughness={0.7} /></mesh>
          </group>
          {/* Striped Lighthouse */}
          <group position={[4.6, 0, -11.5]}>
            {[0, 1, 2, 3, 4].map((i) => (
              <mesh key={i} position={[0, 0.8 + i * 1.15, 0]} castShadow><cylinderGeometry args={[0.85 - i * 0.08, 0.95 - i * 0.08, 1.15, 14]} /><meshStandardMaterial color={i % 2 === 0 ? '#F2EEE6' : '#C93D38'} roughness={0.75} /></mesh>
            ))}
            <mesh position={[0, 6.5, 0]}><cylinderGeometry args={[0.55, 0.55, 0.8, 12]} /><meshBasicMaterial color="#FFF3A8" toneMapped={false} /></mesh>
            <mesh position={[0, 7.2, 0]}><coneGeometry args={[0.72, 0.85, 12]} /><meshStandardMaterial color="#242B36" roughness={0.6} /></mesh>
          </group>
          {/* Dock crates */}
          {[-2.8, -2.0, 2.5].map((dx, i) => (
            <mesh key={dx} position={[dx, 0.42, -5.2 - (i % 2) * 0.5]} castShadow><boxGeometry args={[0.82, 0.82, 0.82]} /><meshStandardMaterial color={i % 2 === 0 ? '#A67A4B' : '#7A5938'} roughness={0.85} /></mesh>
          ))}
        </group>
      );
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

// ---------------------------------------------------------------- Set A: Hero Stage (S1, S2)
const GolfSet: React.FC<{ t: number }> = ({ t }) => {
  const wp = readWorldProps();
  const surf = wp.theme?.surfaces ?? {};
  const accent = wp.theme?.accent || '#8C5B32';
  const signs = wp.signs ?? {};
  const backdrop = wp.backdrop || 'town';

  const geo = useMemo(() => {
    const g = new THREE.PlaneGeometry(110, 110, 48, 48);
    g.rotateX(-Math.PI / 2);
    const p = g.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < p.count; i++) p.setY(i, groundY(p.getX(i), p.getZ(i)));
    g.computeVertexNormals();
    return g;
  }, []);
  const grass = useMemo(() => grassTex(), []);
  const dimples = useMemo(() => dimpleTex(), []);
  const bTitle = signs.board_title || 'SMOOTH = FAST?';
  const bSub = signs.board_sub || 'WAIT & SEE';
  const board = useMemo(() => signTex('#232F2D', accent, bTitle, bSub, '#F7F3EA'), [accent, bTitle, bSub]);
  const dented = t >= T.smashed;
  const hitGlow = clamp(1 - (t - T.smashed) / 0.25);

  return (
    <group position={GOLF_POS}>
      <mesh geometry={geo} receiveShadow>
        <meshStandardMaterial map={grass} color={surf.grassTint || '#FFFFFF'} roughness={0.92} />
      </mesh>
      {/* Flat stage pad */}
      <mesh position={[0.25, 0.015, -0.35]} receiveShadow>
        <cylinderGeometry args={[2.1, 2.2, 0.03, 40]} />
        <meshStandardMaterial color={surf.pad || '#5DA34E'} roughness={0.85} />
      </mesh>
      {/* Wooden tee & hero golf ball */}
      <mesh position={[TEE_BALL_POS[0], 0.11, TEE_BALL_POS[2]]} castShadow>
        <cylinderGeometry args={[0.025, 0.012, 0.22, 12]} />
        <meshStandardMaterial color="#E6CFA0" roughness={0.65} />
      </mesh>
      <mesh position={TEE_BALL_POS} castShadow receiveShadow>
        <sphereGeometry args={[0.145, 36, 28]} />
        <meshStandardMaterial
          color="#FAF8F3"
          map={dented ? dimples : null}
          bumpMap={dented ? dimples : null}
          bumpScale={dented ? 0.028 : 0}
          roughness={dented ? 0.36 : 0.18}
        />
      </mesh>
      {/* Impact flash lines right on "smashed" */}
      {t >= T.smashed && t < T.smashed + 0.25 && (
        <group position={TEE_BALL_POS}>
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
      {/* Chalkboard raised cleanly above Kiggy & NPCs for S1/S2 */}
      <group position={[0.42, 0, -2.15]} rotation={[0, -0.08, 0]}>
        <mesh position={[-0.72, 1.78, 0]} castShadow><boxGeometry args={[0.08, 3.56, 0.08]} /><meshStandardMaterial color="#6D4529" roughness={0.8} /></mesh>
        <mesh position={[0.72, 1.78, 0]} castShadow><boxGeometry args={[0.08, 3.56, 0.08]} /><meshStandardMaterial color="#6D4529" roughness={0.8} /></mesh>
        <mesh position={[0, 3.18, 0.04]} castShadow><boxGeometry args={[1.66, 0.9, 0.07]} /><meshStandardMaterial map={board} roughness={0.78} /></mesh>
      </group>
      {/* Rich theme-matched background buildings/props */}
      <BackdropScenery mode={backdrop} accent={accent} />
      {/* Distant framing trees */}
      {[[-7.2, -11.5, 1.9], [7.8, -11.8, 2.2], [-10.5, -18, 2.8], [11.2, -19.5, 3.0]].map(([x, z, r], i) => (
        <group key={i} position={[x, groundY(x, z), z]}>
          <mesh position={[0, r * 0.55, 0]} castShadow><cylinderGeometry args={[r * 0.12, r * 0.18, r * 1.1, 10]} /><meshStandardMaterial color="#5B3D28" roughness={0.9} /></mesh>
          <mesh position={[0, r * 1.35, 0]} castShadow><dodecahedronGeometry args={[r * 0.85, 1]} /><meshStandardMaterial color={i % 2 === 0 ? '#2F6C36' : '#3C7E3D'} roughness={0.86} /></mesh>
        </group>
      ))}
    </group>
  );
};

// ---------------------------------------------------------------- Set B: Stress-Test / Wind-Tunnel Lab (S3, S4)
const WindTunnelSet: React.FC<{ t: number }> = ({ t }) => {
  const wp = readWorldProps();
  const surf = wp.theme?.surfaces ?? {};
  const signs = wp.signs ?? {};
  const n = shotNo(t);
  const isDimpled = n === 4;
  const dimples = useMemo(() => dimpleTex(), []);
  const sTitle = isDimpled ? (signs.s4_title || 'KIGGY FIX') : (signs.s3_title || 'FAILS TEST');
  const sSub = isDimpled ? (signs.s4_sub || 'LOW STRESS') : (signs.s3_sub || 'HIGH DRAG');
  const sign = useMemo(
    () => signTex('#151936', isDimpled ? '#5EE8FF' : '#FF5B8A', sTitle, sSub),
    [isDimpled, sTitle, sSub],
  );
  const flowPhase = t * 3.8;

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
        <mesh position={[0, 2.2, 0.28]}><boxGeometry args={[0.7, 0.35, 0.08]} /><meshBasicMaterial color="#68E8FF" /></mesh>
        <mesh position={[0, 1.5, 0.28]}><boxGeometry args={[0.55, 0.4, 0.08]} /><meshStandardMaterial color="#D98A36" roughness={0.6} /></mesh>
      </group>
      <group position={[2.25, 0, -2.8]}>
        <mesh position={[0, 1.3, 0]}><boxGeometry args={[1.1, 2.6, 0.5]} /><meshStandardMaterial color="#272D45" roughness={0.65} /></mesh>
        <mesh position={[0, 2.2, 0.28]}><boxGeometry args={[0.7, 0.35, 0.08]} /><meshBasicMaterial color={isDimpled ? '#6BF2A6' : '#FF5B8A'} /></mesh>
        <mesh position={[0, 1.5, 0.28]}><boxGeometry args={[0.55, 0.4, 0.08]} /><meshStandardMaterial color="#586684" roughness={0.6} /></mesh>
      </group>
      {/* Glossy dark bench */}
      <mesh position={[0.15, 0.48, -0.25]} castShadow receiveShadow>
        <boxGeometry args={[4.4, 0.96, 1.35]} />
        <meshStandardMaterial color={surf.bench || '#2A2648'} roughness={0.3} metalness={0.25} />
      </mesh>
      {/* Sign on back wall */}
      <mesh position={[0.18, 2.52, -1.6]}>
        <boxGeometry args={[1.65, 0.88, 0.06]} />
        <meshStandardMaterial map={sign} roughness={0.55} />
      </mesh>
      {/* Glowing cyan wind intake ring */}
      <group position={[-1.45, 1.32, -0.25]} rotation={[0, Math.PI / 2, 0]}>
        <mesh castShadow>
          <torusGeometry args={[0.58, 0.075, 18, 42]} />
          <meshStandardMaterial color="#374368" roughness={0.35} metalness={0.6} />
        </mesh>
        <mesh>
          <torusGeometry args={[0.5, 0.032, 12, 36]} />
          <meshBasicMaterial color="#6CEEFF" toneMapped={false} />
        </mesh>
      </group>
      {/* Pedestal + showcase sphere */}
      <mesh position={[0, 1.05, -0.25]} castShadow>
        <cylinderGeometry args={[0.04, 0.07, 0.25, 14]} />
        <meshStandardMaterial color="#8F9BB8" roughness={0.28} metalness={0.75} />
      </mesh>
      <mesh position={[TUNNEL_BALL_SMOOTH[0] - TUNNEL_POS[0], TUNNEL_BALL_SMOOTH[1], TUNNEL_BALL_SMOOTH[2]]} castShadow receiveShadow>
        <sphereGeometry args={[0.31, 40, 32]} />
        <meshStandardMaterial
          color="#FAF8F3"
          map={isDimpled ? dimples : null}
          bumpMap={isDimpled ? dimples : null}
          bumpScale={isDimpled ? 0.04 : 0}
          roughness={isDimpled ? 0.34 : 0.16}
        />
      </mesh>
      {/* Airflow streamlines (bounded left of NPC face) */}
      {isDimpled
        ? [-0.36, -0.18, 0, 0.18, 0.36].map((off, i) => (
            <group key={i} position={[0, 1.32 + off * 0.92, -0.25 + (i % 2 === 0 ? 0.12 : -0.12)]}>
              <mesh position={[0.04 + ((flowPhase + i * 0.4) % 0.85), 0, 0]} rotation={[0, 0, Math.PI / 2]}>
                <capsuleGeometry args={[0.022, 0.42, 6, 12]} />
                <meshBasicMaterial color={i % 2 === 0 ? '#68F0FF' : '#FFD470'} transparent opacity={0.92} toneMapped={false} />
              </mesh>
              <mesh position={[0.48, Math.sign(off || 1) * 0.05, 0]} rotation={[0, 0, Math.PI / 2]}>
                <cylinderGeometry args={[0.014, 0.014, 0.98, 8]} />
                <meshBasicMaterial color="#5EE8FF" transparent opacity={0.42} toneMapped={false} />
              </mesh>
            </group>
          ))
        : [0, 1, 2, 3, 4, 5].map((i) => {
            const x = 0.36 + ((flowPhase * 0.32 + i * 0.24) % 0.78);
            const r = 0.11 + (x - 0.35) * 0.22;
            return (
              <mesh
                key={i}
                position={[x, 1.32 + Math.sin(flowPhase + i * 1.4) * (0.16 + (i % 3) * 0.10), -0.25 + Math.cos(flowPhase * 0.8 + i) * 0.12]}
              >
                <sphereGeometry args={[r, 14, 10]} />
                <meshBasicMaterial color={i % 2 === 0 ? '#FF4F88' : '#D93BFF'} transparent opacity={clamp(0.64 - (x - 0.35) * 0.38, 0.14, 0.66)} toneMapped={false} />
              </mesh>
            );
          })}
    </group>
  );
};

// ---------------------------------------------------------------- Set C: Workshop Trophy Shelf (S5 + next tease)
const WorkshopSet: React.FC = () => {
  const wp = readWorldProps();
  const surf = wp.theme?.surfaces ?? {};
  const signs = wp.signs ?? {};
  const wood = useMemo(() => woodTex(), []);
  const dimples = useMemo(() => dimpleTex(), []);
  const epLabel = signs.ep_label || 'EP 01';
  const epSub = signs.ep_sub || 'NEW WIN';
  const nextLabel = signs.next_label || 'NEXT EP';
  const nextSub = signs.next_sub || 'COMING SOON';
  const ep1 = useMemo(() => signTex('#1D2430', '#F0A830', epLabel, epSub), [epLabel, epSub]);
  const ep2 = useMemo(() => signTex('#1D2430', wp.theme?.accent || '#E06D22', nextLabel, nextSub), [wp.theme?.accent, nextLabel, nextSub]);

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
      <mesh position={[1.7, 2.38, -2.0]}><boxGeometry args={[0.25, 0.36, 0.25]} /><meshStandardMaterial color="#D98A36" roughness={0.55} /></mesh>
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
      {/* Episode Trophy */}
      <group position={[0.18, 0.96, -0.42]}>
        <mesh position={[0, 0.06, 0]} castShadow><boxGeometry args={[0.36, 0.12, 0.36]} /><meshStandardMaterial color="#1E1A22" roughness={0.4} /></mesh>
        <mesh position={[0, 0.27, 0]} castShadow><sphereGeometry args={[0.16, 28, 22]} /><meshStandardMaterial color="#FAF8F3" map={dimples} bumpMap={dimples} bumpScale={0.03} roughness={0.32} /></mesh>
        <mesh position={[-0.08, 1.48, -1.45]}><boxGeometry args={[0.78, 0.4, 0.04]} /><meshStandardMaterial map={ep1} roughness={0.6} /></mesh>
      </group>
      {/* Next Episode Teaser */}
      <group position={[0.92, 0.96, -0.42]}>
        <mesh position={[0, 0.06, 0]} castShadow><boxGeometry args={[0.46, 0.12, 0.34]} /><meshStandardMaterial color="#1E1A22" roughness={0.4} /></mesh>
        <mesh position={[0, 0.145, 0]} rotation={[0, -0.22, 0]} castShadow><boxGeometry args={[0.56, 0.05, 0.22]} /><meshStandardMaterial color="#C88A4B" roughness={0.48} /></mesh>
        <mesh position={[0.02, 1.48, -1.45]}><boxGeometry args={[0.84, 0.42, 0.04]} /><meshStandardMaterial map={ep2} roughness={0.6} /></mesh>
      </group>
    </group>
  );
};

export const World: React.FC<{ t: number; cam: V3; actors: Actor[] }> = ({ t, cam }) => {
  const tod = todOf(shotNo(t));
  return (
    <>
      {tod === 'day' && <Sky t={t} cam={cam} />}
      {tod === 'day' && <SunGlow t={t} cam={cam} />}
      <GolfSet t={t} />
      <WindTunnelSet t={t} />
      <WorkshopSet />
    </>
  );
};
