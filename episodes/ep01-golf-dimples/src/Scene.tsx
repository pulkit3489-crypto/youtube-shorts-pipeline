// LOCKED LIGHT via the light kit (references/light-kit/LIGHT.md). One visible light per shot: the sun, plus the lamp in the
// lantern in S3. Each light glows, lights and rims the cards and casts shadows; the grade, bloom and depth of field are LightPost.
import React, { useMemo } from 'react';
import * as THREE from 'three';
import { useLoader, useThree } from '@react-three/fiber';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { getInputProps, staticFile } from 'remotion';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { V3, camAt, palette, sunDir, clamp, shotNo, todOf, TUNNEL_BALL_SMOOTH } from './cues';
import { Actor } from './cast';
import { castLook } from './lookmotion';
import { charTexture, setFrame, setLook, CW, CH, PX, OY as CANVAS_OY, FEET } from './draw';
import { setRimLights, lightSide } from './rimcard';
import { LitCard, LightPost, setCardLights, CardLight } from './lightkit';
import { Actor3D } from './actor3d';
import { World, fxLights } from './world';
import { AuditPass, AUDIT } from './audit';
import { getShotAssetSpecifications, getBackdropGradientColors } from './shotAssets';

type BlenderAssetSpec = { shot: number; src: string; offsetX?: number; scale?: number };

const BlenderProp: React.FC<{ asset: BlenderAssetSpec; target: V3 }> = ({ asset, target }) => {
  const gltf = useLoader(GLTFLoader, staticFile(asset.src));
  const model = useMemo(() => {
    const clone = gltf.scene.clone(true);
    clone.traverse((node) => {
      if (node instanceof THREE.Mesh) {
        node.castShadow = true;
        node.receiveShadow = true;
      }
    });
    return clone;
  }, [gltf]);
  return (
    <primitive
      object={model}
      position={[target[0] + (asset.offsetX ?? 0), target[1] + 0.45, target[2]]}
      scale={asset.scale ?? 1}
    />
  );
};

const sunTarget = new THREE.Object3D();
const Setup: React.FC<{ t: number; background?: THREE.Texture | null; paletteTime?: number }> = ({ t, background, paletteTime }) => {
  const { gl, scene, camera } = useThree();
  const pal = palette(paletteTime ?? t);
  scene.background = background ?? new THREE.Color(pal.fog);
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = pal.exp;
  gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap;
  useMemo(() => { const pm = new THREE.PMREMGenerator(gl); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); }, [gl, scene]);
  scene.environmentIntensity = 0.15;
  const c = camAt(t);
  const cam = camera as THREE.PerspectiveCamera;
  cam.position.set(...c.p); cam.up.set(0, 1, 0); cam.lookAt(...c.l); cam.rotateZ(c.r);
  cam.near = c.near; cam.far = 6000; cam.fov = c.f; cam.updateProjectionMatrix();
  return null;
};

// the soft violet contact pool under the feet
let BLOB: THREE.Texture | null = null;
const blobTex = () => {
  if (BLOB) return BLOB;
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d')!;
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, 'rgba(0,0,0,0.85)'); gr.addColorStop(0.45, 'rgba(0,0,0,0.5)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128); BLOB = new THREE.CanvasTexture(c); return BLOB;
};
const Contact: React.FC<{ a: Actor }> = ({ a }) => {
  const s = a.s ?? 1;
  return (
    <group position={[a.pos[0], a.pos[1] + 0.015, a.pos[2]]}>
      <mesh rotation={[-Math.PI / 2, 0, 0]} renderOrder={2}>
        <planeGeometry args={[1.05 * s, 0.58 * s]} />
        <meshBasicMaterial map={blobTex()} color="#1A0E38" transparent opacity={0.34} depthWrite={false} />
      </mesh>
      <mesh position={[0, 0.002, 0]} rotation={[-Math.PI / 2, 0, 0]} renderOrder={3}>
        <planeGeometry args={[0.72 * s, 0.38 * s]} />
        <meshBasicMaterial map={blobTex()} color="#120926" transparent opacity={0.78} depthWrite={false} />
      </mesh>
    </group>
  );
};
const Char: React.FC<{ a: Actor; cam: V3; useActor3D: boolean }> = ({ a, cam, useActor3D }) => {
  if (useActor3D) {
    return <Actor3D actor={a} cameraPosition={cam} />;
  }
  const s = a.s ?? 1;
  const side = lightSide(a.pos, cam, 1.4 * s);
  const tex = charTexture(side ? { ...a.spec, shadeSide: (side > 0 ? -1 : 1) as 1 | -1 } : a.spec);
  const w = (CW / PX) * s, h = (CH / PX) * s;
  const feet = ((CH - (CANVAS_OY + FEET)) / PX) * s;
  const pitch = Math.atan2(cam[1] - (a.pos[1] + 0.9), Math.hypot(cam[0] - a.pos[0], cam[2] - a.pos[2]));
  const tilt = clamp((pitch - 0.25) * 0.75, 0, 0.06);
  return <LitCard id={a.id} tex={tex} base={a.pos} w={w} h={h} yOff={-feet} pivot={a.pivot ?? 1.0 * s} roll={a.roll ?? 0} cam={cam} shadow={!a.noShadow} texPx={[CW, CH]} tilt={tilt} />;
};

const BackdropGradient: React.FC<{ cam: V3; look: V3; fov: number; top: string; horizon: string; bottom: string }> = ({ cam, look, fov, top, horizon, bottom }) => {
  const direction = new THREE.Vector3(...look).sub(new THREE.Vector3(...cam)).normalize();
  const distance = 500;
  const center = new THREE.Vector3(...cam).addScaledVector(direction, distance);
  const height = 2 * distance * Math.tan((fov * Math.PI) / 360) * 1.08;
  const width = height * 9 / 16;
  const uniforms = useMemo(() => ({
    topColor: { value: new THREE.Color(top) },
    horizonColor: { value: new THREE.Color(horizon) },
    bottomColor: { value: new THREE.Color(bottom) },
  }), [top, horizon, bottom]);
  return (
    <mesh position={center.toArray()} renderOrder={-100} onUpdate={(mesh) => mesh.lookAt(...cam)}>
      <planeGeometry args={[width, height]} />
      <shaderMaterial
        uniforms={uniforms}
        vertexShader={`varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`}
        fragmentShader={`varying vec2 vUv; uniform vec3 topColor; uniform vec3 horizonColor; uniform vec3 bottomColor; void main() { float upper = smoothstep(0.48, 1.0, vUv.y); float lower = smoothstep(0.0, 0.56, vUv.y); vec3 low = mix(bottomColor, horizonColor, lower); vec3 color = mix(low, topColor, upper); gl_FragColor = vec4(color, 1.0); }`}
        side={THREE.DoubleSide}
        depthTest={false}
        depthWrite={false}
        toneMapped={false}
      />
    </mesh>
  );
};

export const Scene: React.FC<{ t: number; frame: number; backdrops: { hook: THREE.Texture | null; reveal: THREE.Texture | null } }> = ({ t, frame, backdrops }) => {
  setFrame(frame);
  setLook('locked', false);
  const n = shotNo(t);
  const inputProps = getInputProps() as {
    track?: string;
    useBackdropPlates?: boolean;
    useActor3D?: boolean;
    audit?: boolean;
    blenderAssets?: BlenderAssetSpec[];
  };
  const useActor3D = inputProps.useActor3D === true;
  const blenderAssets = Array.isArray(inputProps.blenderAssets)
    ? inputProps.blenderAssets.filter((asset) => asset.shot === n)
    : [];
  const pal = palette(t);
  const c = camAt(t), tod = todOf(n);
  const assetSpec = getShotAssetSpecifications(t);
  const gradientColors = getBackdropGradientColors(assetSpec);
  // Generated plates are optional only; the default render uses the live 3D sky and layered set.
  const useBackdropPlates = inputProps.useBackdropPlates === true;
  const backdropTexture = useBackdropPlates ? (n === 1 ? backdrops.hook : n === 3 ? backdrops.reveal : null) : null;
  const useBackdrop = Boolean(backdropTexture);
  const hasAuthoredBackground = Boolean(assetSpec?.background?.description || assetSpec?.background?.style);
  const camV = new THREE.Vector3(...c.p), lookV = new THREE.Vector3(...c.l);
  const dist = camV.distanceTo(lookV);
  const look = lookV.clone().sub(camV).normalize().multiplyScalar(Math.min(dist, 40)).add(camV);
  const sd = sunDir(t), sDist = 600;
  const halfView = Math.tan(((c.f * Math.PI) / 180) / 2) * Math.min(dist, 120);
  const sc = clamp(halfView * 1.7 + 4, 6, 160);
  const actors = castLook(t, c.p);
  const pts = fxLights(t).slice(0, 3);
  const card: CardLight[] = [
    { dir: sd, col: pal.sun, i: pal.sunI * 1.12, rim: tod === 'day' ? 0.35 : 1.65 },
    ...pts.map((l) => ({ pos: l.pos, col: l.col, i: l.i, rim: 2.2 })),
  ];
  AUDIT.actors = actors;
  const lead = actors[0];
  setCardLights(card, { amb: pal.amb, ambI: pal.ambI, at: lead?.pos ?? c.l, level: 1.3 / pal.exp });
  setRimLights([{ dir: sd, col: pal.sun, s: pal.sunI * 0.15, shadow: false }, ...pts.map((l, i) => ({ pos: l.pos, col: l.col, s: l.i * 0.35, shadow: i === 0 }))]);
  const audit = inputProps.audit;
  return (
    <>
      <Setup t={t} background={backdropTexture} paletteTime={t} />
      <fog attach="fog" args={[pal.fog, pal.fogNear, pal.fogFar]} />
      <hemisphereLight args={[pal.hemiTop, pal.hemiBot, pal.hemi]} />
      <primitive object={sunTarget} position={[look.x, look.y, look.z]} />
      <directionalLight target={sunTarget} position={[look.x + sd[0] * sDist, look.y + sd[1] * sDist, look.z + sd[2] * sDist]}
        intensity={pal.sunI * 1.12} color={pal.sun} castShadow
        shadow-mapSize-width={2048} shadow-mapSize-height={2048} shadow-normalBias={0.02}
        shadow-camera-left={-sc} shadow-camera-right={sc} shadow-camera-top={sc} shadow-camera-bottom={-sc}
        shadow-camera-near={sDist - 300} shadow-camera-far={sDist + 300} shadow-bias={-0.0004} shadow-radius={2.2} />
      {pts.map((l, i) => <pointLight key={'pl' + i} position={l.pos} intensity={l.i} color={l.col} decay={2} distance={0} castShadow={false}
        shadow-mapSize-width={512} shadow-mapSize-height={512} shadow-bias={-0.0015} shadow-radius={2.0} shadow-camera-near={0.05} shadow-camera-far={40} />)}
      <World t={t} cam={c.p} actors={actors} hideSky={useBackdrop} />
      {blenderAssets.map((asset) => (
        <BlenderProp key={asset.src} asset={asset} target={c.l} />
      ))}
      {!backdropTexture && !hasAuthoredBackground && n === 1 ? <BackdropGradient cam={c.p} look={c.l} fov={c.f} top={gradientColors?.[0] ?? "#3978B5"} horizon={gradientColors?.[1] ?? "#B8D9DF"} bottom={gradientColors?.[2] ?? "#D7B58A"} /> : null}
      {!backdropTexture && !hasAuthoredBackground && n === 3 ? <BackdropGradient cam={c.p} look={c.l} fov={c.f} top={gradientColors?.[0] ?? "#172B5B"} horizon={gradientColors?.[1] ?? "#3B83A1"} bottom={gradientColors?.[2] ?? "#D18A54"} /> : null}
      {actors.map((a) => <Char key={a.id} a={a} cam={c.p} useActor3D={useActor3D} />)}
      {actors.map((a) => <Contact key={'c' + a.id} a={a} />)}
      {audit ? <AuditPass frame={frame} /> : <LightPost fd={c.fd} ap={c.ap} bloom={tod === 'tunnel' ? 0.34 : 0.18} expo={pal.exp} metal={1.2} />}
    </>
  );
};
