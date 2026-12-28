import React, { useMemo } from 'react';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import * as THREE from 'three';
import type { Actor } from './cast';
import type { CharSpec } from './draw';

type Props = { actor: Actor; cameraPosition: [number, number, number] };
const SKIN = '#F4EBDC';
const INK = '#171217';

const Mat: React.FC<{ color: string; roughness?: number; metalness?: number }> = ({ color, roughness = 0.62, metalness = 0.02 }) => (
  <meshStandardMaterial color={color} roughness={roughness} metalness={metalness} />
);

const Limb: React.FC<{ length: number; radius: number; color: string; position: [number, number, number] }> = ({ length, radius, color, position }) => (
  <mesh position={position} castShadow receiveShadow>
    <capsuleGeometry args={[radius, Math.max(0.08, length - radius * 2), 5, 8]} />
    <Mat color={color} />
  </mesh>
);

const Face: React.FC<{ spec: CharSpec }> = ({ spec }) => {
  const eyeY = 0.02;
  const eyeScaleY = spec.eyes === 'half' ? 0.58 : 1;
  const ring = spec.eyes === 'ring' || spec.eyes === 'sparkle';
  const mouth = spec.mouth ?? 'line';
  return (
    <group position={[0, 0, 0.345]}>
      {[-1, 1].map((side) => (
        <group key={side} position={[side * 0.205, eyeY, 0]}>
          {ring && <mesh scale={[0.105, 0.105, 0.035]}><sphereGeometry args={[1, 16, 12]} /><meshStandardMaterial color="#FFFFFF" roughness={0.42} /></mesh>}
          <mesh position={[0, 0, 0.026]} scale={[0.052, 0.066 * eyeScaleY, 0.035]}>
            <sphereGeometry args={[1, 16, 12]} /><Mat color={INK} roughness={0.35} />
          </mesh>
          {spec.eyes === 'sparkle' && <mesh position={[-0.018, 0.022, 0.06]}><sphereGeometry args={[0.018, 8, 8]} /><Mat color="#FFFFFF" /></mesh>}
          <mesh position={[0, 0.145 + (spec.brow ?? 0) * 0.025, 0.01]} rotation={[0, 0, side * (spec.brow ?? 0) * 0.12]}>
            <boxGeometry args={[0.19, 0.035, 0.035]} /><Mat color={INK} />
          </mesh>
        </group>
      ))}
      {mouth === 'o' || mouth === 'open' || mouth === 'yawn' ? (
        <mesh position={[0, -0.19, 0.045]} scale={[0.07, 0.09, 0.035]}>
          <sphereGeometry args={[1, 16, 12]} /><Mat color={INK} />
        </mesh>
      ) : (
        <mesh position={[0, -0.18, 0.035]} rotation={[0, 0, mouth === 'smirk' ? -0.16 : 0]}>
          <boxGeometry args={[mouth === 'grin' || mouth === 'laughHold' ? 0.19 : 0.14, 0.025, 0.025]} /><Mat color={INK} />
        </mesh>
      )}
    </group>
  );
};

export const Actor3D: React.FC<Props> = ({ actor, cameraPosition }) => {
  const s = actor.spec;
  const isHero = s.outfit === 'pip' || (s.outfit as string) === 'kiggy';
  const yaw = Math.atan2(cameraPosition[0] - actor.pos[0], cameraPosition[2] - actor.pos[2]);
  const headY = 1.64 + (s.headDY ?? 0) / 220;
  const torsoY = 0.94 + (s.bodyY ?? 0) / 220;
  const lean = s.lean ?? 0;
  const coat = s.coat || '#59616C';
  const trouser = s.trousers || '#343238';
  const sleeve = isHero ? (s.accent || '#F5F4EE') : (s.accent || coat);
  const hair = '#F5D245';
  const headGeometry = useMemo(() => new RoundedBoxGeometry(0.78, 0.74, 0.68, 4, 0.14), []);
  const headScale: [number, number, number] = s.headShape === 'squircle'
    ? [1.04, 1.0, 1.0] : s.headShape === 'egg' ? [0.94, 1.08, 0.98] : [1.0, 1.0, 1.0];
  return (
    <group position={actor.pos} rotation={[0, yaw, 0]} scale={actor.s ?? 1}>
      <group rotation={[0, 0, -lean]}>
        {/* Separate torso, sleeves, shirt and trousers give the character real volume and parallax. */}
        <mesh position={[0, torsoY, 0]} castShadow receiveShadow>
          <boxGeometry args={[0.76, 0.76, 0.44]} /><Mat color={coat} />
        </mesh>
        {isHero && (
          <mesh position={[0, torsoY + 0.02, 0.228]} castShadow>
            <boxGeometry args={[0.25, 0.49, 0.025]} /><Mat color="#FBFAF4" />
          </mesh>
        )}
        {isHero && (
          <mesh position={[0.075, torsoY + 0.02, 0.247]}>
            <sphereGeometry args={[0.055, 12, 10]} /><Mat color="#83BE3F" />
          </mesh>
        )}
        {[-1, 1].map((side) => (
          <group key={side} position={[side * 0.46, torsoY + 0.28, 0]} rotation={[0, 0, side < 0 ? -(s.armL ?? 0.25) : (s.armR ?? 0.25)]}>
            <Limb length={0.55} radius={0.145} color={sleeve} position={[0, -0.27, 0]} />
            <group position={[0, -0.53, 0]} rotation={[0, 0, side < 0 ? (s.bendL ?? 20) * 0.012 : -(s.bendR ?? 20) * 0.012]}>
              <Limb length={0.43} radius={0.125} color={sleeve} position={[0, -0.21, 0]} />
              <mesh position={[0, -0.44, 0.015]} castShadow><sphereGeometry args={[0.12, 12, 10]} /><Mat color={SKIN} /></mesh>
              {side > 0 && s.propR && s.propR !== 'none' && (
                <group position={[0.02, -0.47, 0.04]} rotation={[0, 0, -0.28]}>
                  <mesh castShadow rotation={[0, 0, Math.PI / 2]}>
                    <cylinderGeometry args={[0.035, 0.035, 0.34, 10]} /><Mat color="#8A6238" />
                  </mesh>
                  {s.propR === 'gavel' && (
                    <mesh position={[0, 0.18, 0]} castShadow>
                      <boxGeometry args={[0.27, 0.11, 0.13]} /><Mat color="#76513B" />
                    </mesh>
                  )}
                  {['pointer', 'stick', 'pencil', 'chalk', 'flag'].includes(s.propR) && (
                    <mesh position={[0, 0.2, 0]} castShadow>
                      <cylinderGeometry args={[0.025, 0.025, 0.12, 8]} /><Mat color={s.propR === 'pencil' ? '#E6B33A' : '#C6A36B'} />
                    </mesh>
                  )}
                </group>
              )}
            </group>
          </group>
        ))}
        {[-1, 1].map((side) => (
          <group key={side} position={[side * 0.22, 0.49, 0]} rotation={[0, 0, side < 0 ? (s.legL ?? 0) : -(s.legR ?? 0)]}>
            <Limb length={0.52} radius={0.15} color={trouser} position={[0, -0.25, 0]} />
            <mesh position={[side * 0.035, -0.53, 0.085]} castShadow receiveShadow>
              <boxGeometry args={[0.31, 0.16, 0.48]} /><Mat color={isHero ? '#F7F6F2' : '#27282D'} />
            </mesh>
            {isHero && <mesh position={[side * 0.035, -0.48, 0.28]}><boxGeometry args={[0.19, 0.07, 0.08]} /><Mat color="#83BE3F" /></mesh>}
          </group>
        ))}
      </group>
      <group position={[0, headY, 0]} rotation={[0, 0, s.headRot ?? 0]}>
        <mesh geometry={headGeometry} scale={headScale} castShadow receiveShadow>
          <Mat color={SKIN} roughness={0.72} />
        </mesh>
        <Face spec={s} />
        {isHero ? (
          <>
            <mesh position={[0, 0.31, -0.015]} scale={[0.37, 0.19, 0.31]} castShadow>
              <sphereGeometry args={[1, 18, 12]} /><Mat color={hair} roughness={0.58} />
            </mesh>
            {[-0.29, -0.19, -0.08, 0.06, 0.2, 0.3].map((x, i) => (
              <mesh key={i} position={[x, 0.46 + (i % 2) * 0.035, 0]} rotation={[0, 0, (i - 2.5) * -0.13]} castShadow>
                <coneGeometry args={[0.13, 0.34 + (i % 3) * 0.035, 5]} /><Mat color={hair} roughness={0.56} />
              </mesh>
            ))}
          </>
        ) : s.hat && s.hat !== 'none' ? (
          <mesh position={[0, 0.34, 0]} castShadow><cylinderGeometry args={[0.3, 0.34, 0.18, 12]} /><Mat color={s.hatCol || coat} /></mesh>
        ) : null}
      </group>
    </group>
  );
};
