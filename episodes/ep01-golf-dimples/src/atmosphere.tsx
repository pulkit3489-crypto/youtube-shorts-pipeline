import React, { useMemo, useRef } from 'react';
import * as THREE from 'three';
import { useFrame, useThree } from '@react-three/fiber';
import type { V3 } from './cues';

type AtmosphereProps = { t: number; cam: V3; tone: string };

// Small camera-space particles add environmental motion without extra models,
// dependencies, network requests, or expensive post-processing.
export const Atmosphere: React.FC<AtmosphereProps> = ({ t, cam, tone }) => {
  const points = useRef<THREE.Points>(null);
  const { camera } = useThree();
  const base = useMemo(() => Array.from({ length: 26 }, (_, i) => ({
    x: Math.sin(i * 91.7) * 4,
    y: Math.sin(i * 37.1 + 2.4) * 6.5,
    z: -7 - (Math.sin(i * 17.3 + 0.8) * 0.5 + 0.5) * 17,
    phase: i * 1.71,
    speed: 0.22 + (i % 5) * 0.055,
  })), []);
  const geometry = useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(base.length * 3), 3));
    return g;
  }, [base]);

  useFrame(() => {
    if (!points.current) return;
    const attr = geometry.getAttribute('position') as THREE.BufferAttribute;
    const values = attr.array as Float32Array;
    for (let i = 0; i < base.length; i++) {
      const p = base[i];
      values[i * 3] = p.x + Math.sin(t * p.speed + p.phase) * 0.16;
      values[i * 3 + 1] = p.y + Math.sin(t * p.speed * 0.7 + p.phase) * 0.24;
      values[i * 3 + 2] = p.z;
    }
    attr.needsUpdate = true;
    points.current.position.set(...cam);
    points.current.quaternion.copy(camera.quaternion);
  });

  return (
    <points ref={points} geometry={geometry} frustumCulled={false} renderOrder={5}>
      <pointsMaterial color={tone} size={0.045} sizeAttenuation transparent opacity={0.2} depthWrite={false} />
    </points>
  );
};
