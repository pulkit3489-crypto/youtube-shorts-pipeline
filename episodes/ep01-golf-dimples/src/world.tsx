// Episode 1 Trial Reel world: 3 physical sets far apart (Set A golf tee box x=0, Set B wind tunnel x=80, Set C workshop x=160).
import React, { useMemo } from 'react';
import * as THREE from 'three';
import { V3, palette, sunDir, shotNo, todOf, groundY, GOLF_POS, TUNNEL_POS, SHOP_POS, TEE_BALL_POS, TUNNEL_BALL_SMOOTH, T, clamp } from './cues';
import type { Actor } from './cast';
import { skyMaterial } from './nature';
import { ct, glowTex } from './tex2';

export type FxLight = { pos: V3; col: string; i: number };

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
  // Mowed fairway stripes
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

const signTex = (key: string, bg: string, border: string, title: string, sub?: string, txtCol = '#FAF7F0') =>
  ct(key, 512, 280, (g) => {
    g.fillStyle = bg;
    g.fillRect(0, 0, 512, 280);
    g.strokeStyle = border;
    g.lineWidth = 14;
    g.strokeRect(12, 12, 488, 256);
    g.fillStyle = txtCol;
    g.font = '800 46px sans-serif';
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.fillText(title, 256, sub ? 112 : 142);
    if (sub) {
      g.fillStyle = '#F0A830';
      g.font = '700 40px sans-serif';
      g.fillText(sub, 256, 190);
    }
  });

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

// ---------------------------------------------------------------- Set A: Golf Fairway Tee Box (S1, S2)
const GolfSet: React.FC<{ t: number }> = ({ t }) => {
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
  const board = useMemo(() => signTex('smoothSign', '#232F2D', '#8C5B32', 'SMOOTH = FAST?', 'WAIT & SEE', '#F7F3EA'), []);
  const dented = t >= T.smashed;
  const hitGlow = clamp(1 - (t - T.smashed) / 0.25);

  return (
    <group position={GOLF_POS}>
      <mesh geometry={geo} receiveShadow>
        <meshStandardMaterial map={grass} roughness={0.92} />
      </mesh>
      {/* Flat tee box pad */}
      <mesh position={[0.25, 0.015, -0.35]} receiveShadow>
        <cylinderGeometry args={[2.1, 2.2, 0.03, 40]} />
        <meshStandardMaterial color="#5DA34E" roughness={0.85} />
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
      {/* Chalkboard raised cleanly above Pip's beanie pom-pom for S1/S2 */}
      <group position={[0.42, 0, -2.15]} rotation={[0, -0.08, 0]}>
        <mesh position={[-0.72, 1.65, 0]} castShadow><boxGeometry args={[0.08, 3.3, 0.08]} /><meshStandardMaterial color="#6D4529" roughness={0.8} /></mesh>
        <mesh position={[0.72, 1.65, 0]} castShadow><boxGeometry args={[0.08, 3.3, 0.08]} /><meshStandardMaterial color="#6D4529" roughness={0.8} /></mesh>
        <mesh position={[0, 2.95, 0.04]} castShadow><boxGeometry args={[1.66, 0.9, 0.07]} /><meshStandardMaterial map={board} roughness={0.78} /></mesh>
      </group>
      {/* Distant fairway flagstick + rounded trees for depth */}
      <group position={[2.8, groundY(2.8, -14), -14]}>
        <mesh position={[0, 1.5, 0]} castShadow><cylinderGeometry args={[0.035, 0.035, 3, 10]} /><meshStandardMaterial color="#F2F0EB" roughness={0.5} /></mesh>
        <mesh position={[0.35, 2.75, 0]}><boxGeometry args={[0.7, 0.42, 0.03]} /><meshStandardMaterial color="#E04338" roughness={0.65} /></mesh>
      </group>
      {[[-5.5, -10, 1.8], [6.2, -11, 2.2], [-9, -17, 2.8], [10.5, -19, 3.0]].map(([x, z, r], i) => (
        <group key={i} position={[x, groundY(x, z), z]}>
          <mesh position={[0, r * 0.55, 0]} castShadow><cylinderGeometry args={[r * 0.12, r * 0.18, r * 1.1, 10]} /><meshStandardMaterial color="#5B3D28" roughness={0.9} /></mesh>
          <mesh position={[0, r * 1.35, 0]} castShadow><dodecahedronGeometry args={[r * 0.85, 1]} /><meshStandardMaterial color={i % 2 === 0 ? '#2F6C36' : '#3C7E3D'} roughness={0.86} /></mesh>
        </group>
      ))}
    </group>
  );
};

// ---------------------------------------------------------------- Set B: Wind-Tunnel Test Bench (S3, S4)
const WindTunnelSet: React.FC<{ t: number }> = ({ t }) => {
  const n = shotNo(t);
  const isDimpled = n === 4;
  const dimples = useMemo(() => dimpleTex(), []);
  const sign = useMemo(
    () => signTex(isDimpled ? 'tunDim' : 'tunSmo', '#151936', isDimpled ? '#5EE8FF' : '#FF5B8A', isDimpled ? 'DIMPLED BALL' : 'SMOOTH BALL', isDimpled ? 'LOW DRAG' : 'GIANT WAKE'),
    [isDimpled],
  );
  const flowPhase = t * 3.8;

  return (
    <group position={TUNNEL_POS}>
      {/* Studio floor & violet back wall */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]} receiveShadow>
        <planeGeometry args={[26, 20]} />
        <meshStandardMaterial color="#1C1938" roughness={0.35} metalness={0.18} />
      </mesh>
      <mesh position={[0, 3.2, -3.2]} receiveShadow>
        <planeGeometry args={[22, 8]} />
        <meshStandardMaterial color="#23204A" roughness={0.78} />
      </mesh>
      {/* Glossy dark bench */}
      <mesh position={[0.15, 0.48, -0.25]} castShadow receiveShadow>
        <boxGeometry args={[4.4, 0.96, 1.35]} />
        <meshStandardMaterial color="#2A2648" roughness={0.3} metalness={0.25} />
      </mesh>
      {/* Sign on back wall */}
      <mesh position={[0.18, 2.38, -1.6]}>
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
      {/* Pedestal + showcase ball */}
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
      {/* Airflow streamlines: red swirling wake (S3) vs tight horizontal cyan-gold laminar ribbons (S4, starting at ball so Pip's face stays unobstructed) */}
      {isDimpled
        ? [-0.36, -0.18, 0, 0.18, 0.36].map((off, i) => (
            <group key={i} position={[0, 1.32 + off * 0.92, -0.25 + (i % 2 === 0 ? 0.12 : -0.12)]}>
              <mesh position={[0.05 + ((flowPhase + i * 0.5) % 1.45), 0, 0]} rotation={[0, 0, Math.PI / 2]}>
                <capsuleGeometry args={[0.022, 0.48, 6, 12]} />
                <meshBasicMaterial color={i % 2 === 0 ? '#68F0FF' : '#FFD470'} transparent opacity={0.92} toneMapped={false} />
              </mesh>
              <mesh position={[0.72, Math.sign(off || 1) * 0.05, 0]} rotation={[0, 0, Math.PI / 2]}>
                <cylinderGeometry args={[0.014, 0.014, 1.55, 8]} />
                <meshBasicMaterial color="#5EE8FF" transparent opacity={0.42} toneMapped={false} />
              </mesh>
            </group>
          ))
        : [0, 1, 2, 3, 4, 5, 6].map((i) => {
            const x = 0.42 + ((flowPhase * 0.35 + i * 0.34) % 1.45);
            const r = 0.14 + (x - 0.35) * 0.28;
            return (
              <mesh
                key={i}
                position={[x, 1.32 + Math.sin(flowPhase + i * 1.4) * (0.18 + (i % 3) * 0.12), -0.25 + Math.cos(flowPhase * 0.8 + i) * 0.14]}
              >
                <sphereGeometry args={[r, 16, 12]} />
                <meshBasicMaterial color={i % 2 === 0 ? '#FF4F88' : '#D93BFF'} transparent opacity={clamp(0.68 - (x - 0.4) * 0.32, 0.15, 0.7)} toneMapped={false} />
              </mesh>
            );
          })}
    </group>
  );
};

// ---------------------------------------------------------------- Set C: Workshop Trophy Shelf (S5 + Ep 02 tease)
const WorkshopSet: React.FC = () => {
  const wood = useMemo(() => woodTex(), []);
  const dimples = useMemo(() => dimpleTex(), []);
  const ep1 = useMemo(() => signTex('ep1Tag', '#1D2430', '#F0A830', 'EP 01', 'DENTED BALL'), []);
  const ep2 = useMemo(() => signTex('ep2Tag', '#1D2430', '#E06D22', 'NEXT: EP 02', 'F1 PLANK'), []);

  return (
    <group position={SHOP_POS}>
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[24, 20]} />
        <meshStandardMaterial color="#251A28" roughness={0.55} />
      </mesh>
      <mesh position={[0, 3.0, -2.1]} receiveShadow>
        <planeGeometry args={[18, 7]} />
        <meshStandardMaterial color="#342636" roughness={0.8} />
      </mesh>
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
      {/* Ep 01 Trophy: Dented Golf Ball */}
      <group position={[0.18, 0.96, -0.42]}>
        <mesh position={[0, 0.06, 0]} castShadow><boxGeometry args={[0.36, 0.12, 0.36]} /><meshStandardMaterial color="#1E1A22" roughness={0.4} /></mesh>
        <mesh position={[0, 0.27, 0]} castShadow><sphereGeometry args={[0.16, 36, 28]} /><meshStandardMaterial color="#FAF8F3" map={dimples} bumpMap={dimples} bumpScale={0.03} roughness={0.32} /></mesh>
        <mesh position={[0, 0.62, -0.35]}><boxGeometry args={[0.68, 0.36, 0.04]} /><meshStandardMaterial map={ep1} roughness={0.6} /></mesh>
      </group>
      {/* Ep 02 Teaser: Wooden F1 Skid Plank (seated flush on pedestal top y=0.12) */}
      <group position={[0.92, 0.96, -0.42]}>
        <mesh position={[0, 0.06, 0]} castShadow><boxGeometry args={[0.46, 0.12, 0.34]} /><meshStandardMaterial color="#1E1A22" roughness={0.4} /></mesh>
        <mesh position={[0, 0.145, 0]} rotation={[0, -0.22, 0]} castShadow><boxGeometry args={[0.56, 0.05, 0.22]} /><meshStandardMaterial color="#C88A4B" roughness={0.48} /></mesh>
        <mesh position={[0, 0.62, -0.35]}><boxGeometry args={[0.74, 0.38, 0.04]} /><meshStandardMaterial map={ep2} roughness={0.6} /></mesh>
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
