import React, { useEffect, useState } from 'react';
import { AbsoluteFill, Audio, staticFile, useCurrentFrame, delayRender, continueRender, getInputProps } from 'remotion';
import { ThreeCanvas } from '@remotion/three';
import { loadFont as loadInter } from '@remotion/google-fonts/Inter';
import * as THREE from 'three';
import { TextureLoader } from 'three';
import { Scene } from './Scene';
import { FPS, camAt, clamp, shotStart } from './cues';
import words from './words.json';

const inter = loadInter('normal', { weights: ['700', '900'], subsets: ['latin'] });

// one word at a time, just below the middle
const Captions: React.FC<{ t: number; stroke?: string; accent?: string }> = ({ t, stroke = '#000', accent = '#fff' }) => {
  const W = words as { w: string; s: number; e: number }[];
  // Keep captions in short, scan-friendly phrase groups. Break on punctuation,
  // three words, or a 25-character visual width budget to prevent long-line clutter.
  const groups: { start: number; end: number; words: string[]; index: number }[] = [];
  let current: string[] = [];
  let groupStart = 0;
  let groupEnd = 0;
  for (let k = 0; k < W.length; k++) {
    if (current.length === 0) groupStart = W[k].s;
    const cleanWord = W[k].w.replace(/["“”]/g, '').replace(/[.,!?:;]+$/, '');
    const candidate = [...current, cleanWord];
    const punctuation = /[.!?]["”']?$/.test(W[k].w);
    const exceedsWidth = current.length > 0 && candidate.join(' ').length > 25;
    if (exceedsWidth) {
      groups.push({ start: groupStart, end: groupEnd + 0.12, words: current, index: groups.length });
      current = [];
      groupStart = W[k].s;
    }
    current.push(cleanWord);
    groupEnd = W[k].e;
    if (current.length >= 3 || punctuation || k === W.length - 1) {
      groups.push({ start: groupStart, end: groupEnd + 0.12, words: current, index: groups.length });
      current = [];
    }
  }
  let active = -1;
  for (let k = 0; k < groups.length; k++) {
    if (groups[k].start <= t + 0.02) active = k;
    else break;
  }
  if (active < 0) return null;
  const group = groups[active];
  const nextStart = active + 1 < groups.length ? groups[active + 1].start : group.end + 0.2;
  if (t > Math.min(group.end, nextStart)) return null;
  const rawPop = clamp((t - group.start + 0.02) / 0.14);
  const c1 = 1.70158;
  const c3 = c1 + 1;
  const pop = 1 + c3 * Math.pow(rawPop - 1, 3) + c1 * Math.pow(rawPop - 1, 2);
  const textColor = group.index % 4 === 0 ? accent : '#fff';
  return (
    <div style={{ position: 'absolute', left: 84, right: 84, top: 1160, textAlign: 'center' }}>
      <span style={{
        display: 'inline-block', transform: 'scale(' + (0.90 + 0.10 * pop) + ')',
        maxWidth: 900, fontFamily: inter.fontFamily, fontWeight: 900,
        fontSize: 58, lineHeight: 1.08, color: textColor,
        WebkitTextStroke: '7px ' + stroke, paintOrder: 'stroke fill',
        textShadow: '0 4px 12px rgba(0,0,0,0.5)',
      }}>{group.words.join(' ')}</span>
    </div>
  );
};

// white comic speed lines when the camera moves fast
const SpeedLines: React.FC<{ t: number }> = ({ t }) => {
  if (shotStart(t) !== shotStart(t + 1 / FPS) || shotStart(t) !== shotStart(t - 1 / FPS)) return null;
  const a = camAt(t), b = camAt(t + 1 / FPS);
  const v = Math.hypot(b.p[0] - a.p[0], b.p[1] - a.p[1], b.p[2] - a.p[2]) * FPS;
  const o = clamp((v - 8) / 6) * 0.4;
  if (o <= 0.01) return null;
  const lines = Array.from({ length: 28 }, (_, i) => {
    const an = (i / 28) * Math.PI * 2 + Math.sin(i * 7.3) * 0.1;
    const r0 = 560 + ((i * 97 + Math.floor(t * 20) * 31) % 200), len = 260 + ((i * 53) % 220);
    return <line key={i} x1={540 + Math.cos(an) * r0} y1={960 + Math.sin(an) * r0 * 1.4} x2={540 + Math.cos(an) * (r0 + len)} y2={960 + Math.sin(an) * (r0 + len) * 1.4} stroke="white" strokeWidth={6 + (i % 3) * 3} strokeLinecap="round" />;
  });
  return <svg width={1080} height={1920} style={{ position: 'absolute', opacity: o }}>{lines}</svg>;
};

let GRAIN_DATA_URL: string | null = null;
const getGrainTile = (): string => {
  if (GRAIN_DATA_URL !== null) return GRAIN_DATA_URL;
  if (typeof document === 'undefined') return '';
  const size = 128;
  const c = document.createElement('canvas');
  c.width = size;
  c.height = size;
  const ctx = c.getContext('2d');
  if (!ctx) return '';
  const img = ctx.createImageData(size, size);
  let seed = 0x51f15e;
  for (let i = 0; i < img.data.length; i += 4) {
    seed = (seed * 1664525 + 1013904223) >>> 0;
    const v = seed >>> 24;
    img.data[i] = v;
    img.data[i + 1] = v;
    img.data[i + 2] = v;
    img.data[i + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
  GRAIN_DATA_URL = c.toDataURL('image/png');
  return GRAIN_DATA_URL;
};

// Lightweight cached grain overlay (avoids per-frame 1080x1920 SVG feTurbulence on CPU WebGL).
const FilmGrainOverlay: React.FC<{ frame: number }> = ({ frame }) => {
  const tile = getGrainTile();
  if (!tile) return null;
  const step = Math.floor(frame) % 6;
  const ox = (step * 37) % 128;
  const oy = (step * 59) % 128;
  return (
    <div style={{
      position: 'absolute', inset: 0, pointerEvents: 'none', opacity: 0.04,
      backgroundImage: `url(${tile})`,
      backgroundRepeat: 'repeat',
      backgroundSize: '128px 128px',
      backgroundPosition: `${ox}px ${oy}px`,
    }} />
  );
};

export const Video: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const [handle] = useState(() => delayRender('fonts'));
  const [assetHandle] = useState(() => delayRender('backdrop assets'));
  const [backdrops, setBackdrops] = useState<{ hook: THREE.Texture | null; reveal: THREE.Texture | null } | null>(null);
  const [ready, setReady] = useState(false);
  useEffect(() => {
    let cancelled = false;
    const assetProps = getInputProps() as { backdropAssets?: { hook?: string; reveal?: string } };
    const hookPath = assetProps.backdropAssets?.hook;
    const revealPath = assetProps.backdropAssets?.reveal;
    if (!hookPath || !revealPath) {
      setBackdrops({ hook: null, reveal: null });
      continueRender(assetHandle);
      return () => { cancelled = true; };
    }
    const loader = new TextureLoader();
    const load = (path: string) => new Promise<THREE.Texture | null>((resolve) => {
      loader.load(
        staticFile(path),
        (texture) => {
          texture.colorSpace = THREE.SRGBColorSpace;
          resolve(texture);
        },
        undefined,
        () => resolve(null),
      );
    });
    Promise.all([
      load(hookPath),
      load(revealPath),
    ]).then(([hook, reveal]) => {
      if (cancelled) {
        hook?.dispose();
        reveal?.dispose();
        return;
      }
      setBackdrops({ hook, reveal });
      continueRender(assetHandle);
    });
    return () => { cancelled = true; };
  }, [assetHandle]);
  useEffect(() => {
    const done = () => { setReady(true); continueRender(handle); };
    const timer = setTimeout(done, 4000);
    Promise.all([inter.waitUntilDone().catch(() => {}), document.fonts.ready]).then(() => { clearTimeout(timer); done(); });
    return () => clearTimeout(timer);
  }, [handle]);
  const props = getInputProps() as {
    noCaptions?: boolean;
    noAudio?: boolean;
    theme?: { bgHex?: string; accent?: string; captionStroke?: string };
  };
  const bgHex = props.theme?.bgHex || '#10141c';
  const accent = props.theme?.accent || '#fff';
  const stroke = props.theme?.captionStroke || '#000';
  return (
    <AbsoluteFill style={{ backgroundColor: bgHex }}>
      {ready && backdrops && (
        <ThreeCanvas width={1080} height={1920} dpr={1} gl={{ antialias: true, preserveDrawingBuffer: true }} camera={{ fov: 40, position: [0, 2, 6] }} shadows>
          <Scene t={t} frame={frame} backdrops={backdrops} />
        </ThreeCanvas>
      )}
      {/* Cinematic finishing layers: soft vignette, drifting warm light leak, subtle film grain, brief cut flash */}
      <div style={{
        position: 'absolute', inset: 0, pointerEvents: 'none',
        background: 'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 56%, rgba(8,6,18,0.46) 100%)',
        borderTop: props.theme?.accent ? `6px solid ${accent}aa` : undefined,
      }} />
      <div style={{
        position: 'absolute', inset: 0, pointerEvents: 'none',
        background: `radial-gradient(circle at ${14 + Math.sin(t * 0.45) * 6}% ${12 + Math.cos(t * 0.35) * 5}%, rgba(255,198,125,0.16) 0%, rgba(255,170,90,0) 44%)`,
        mixBlendMode: 'screen',
      }} />
      <FilmGrainOverlay frame={frame} />
      {(() => {
        const dtCut = t - shotStart(t);
        if (t <= 0.05 || dtCut >= 0.12) return null;
        const o = (1 - dtCut / 0.12) * 0.14;
        return (
          <div style={{
            position: 'absolute', inset: 0, pointerEvents: 'none',
            background: 'linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(255,250,240,0.9) 50%, rgba(255,255,255,0) 100%)',
            opacity: o,
          }} />
        );
      })()}
      {!props.noCaptions && <Captions t={t} stroke={stroke} accent={accent} />}
      {!props.noAudio && <Audio src={staticFile('mix.wav')} />}
    </AbsoluteFill>
  );
};
