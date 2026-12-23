// PIP KIT: recurring host costume kit for the "Looks Stupid. Works." series.
// Built strictly on the locked body plan of draw.ts (setLook('locked')).
// Hero marker: burnt-amber knit beanie (#E06D22) with round brass goggles + bright mustard scarf (#F0A830)
// over a deep teal explorer jacket (#1D4E5F).
import type { CharSpec } from './draw';

export const isPip = (s: CharSpec) => (s.outfit as string) === 'pip';

const shade = (hex: string, k: number) => {
  const n = parseInt(hex.slice(1), 16);
  const f = (v: number) => Math.max(0, Math.min(255, Math.round(v * k)));
  return '#' + [f((n >> 16) & 255), f((n >> 8) & 255), f(n & 255)].map((v) => v.toString(16).padStart(2, '0')).join('');
};

export function pipBody(g: CanvasRenderingContext2D, s: CharSpec, L: string) {
  const coat = s.coat; // #1D4E5F deep teal explorer jacket
  const dk = shade(coat, 0.72);
  const lt = shade(coat, 1.24);
  const acc = s.accent || '#F0A830'; // mustard-amber scarf & trims
  const accDk = shade(acc, 0.76);
  g.lineCap = 'round';
  g.lineJoin = 'round';

  // Panel seam & inner cream turtleneck collar
  g.fillStyle = '#F0EAE0';
  g.strokeStyle = L;
  g.lineWidth = 3;
  g.beginPath();
  g.moveTo(106, 180);
  g.quadraticCurveTo(128, 173, 150, 180);
  g.lineTo(148, 195);
  g.quadraticCurveTo(128, 200, 108, 195);
  g.closePath();
  g.fill();
  g.stroke();

  // Layered jacket center placket + crisp brass snaps
  g.fillStyle = dk;
  g.beginPath();
  g.roundRect(118, 198, 20, 98, 4);
  g.fill();
  g.strokeStyle = L;
  g.lineWidth = 2.8;
  g.stroke();
  for (const yy of [218, 240, 262, 282]) {
    g.fillStyle = '#E6B84C';
    g.strokeStyle = L;
    g.lineWidth = 1.6;
    g.beginPath();
    g.arc(128, yy, 3.8, 0, Math.PI * 2);
    g.fill();
    g.stroke();
    g.fillStyle = 'rgba(255,248,210,0.7)';
    g.beginPath();
    g.arc(126.8, yy - 1.2, 1.3, 0, Math.PI * 2);
    g.fill();
  }

  // Diagonal leather crossbody strap (explorer/tester silhouette)
  g.strokeStyle = L;
  g.lineWidth = 13;
  g.beginPath();
  g.moveTo(74, 196);
  g.lineTo(182, 286);
  g.stroke();
  g.strokeStyle = '#6A4125';
  g.lineWidth = 7.5;
  g.beginPath();
  g.moveTo(74, 196);
  g.lineTo(182, 286);
  g.stroke();
  // Brass buckle on strap
  g.fillStyle = '#E6B84C';
  g.strokeStyle = L;
  g.lineWidth = 2;
  g.beginPath();
  g.roundRect(142, 246, 16, 12, 2);
  g.fill();
  g.stroke();

  // Two bellows chest pockets with ochre stitching
  for (const px of [72, 150]) {
    g.fillStyle = lt;
    g.strokeStyle = L;
    g.lineWidth = 2.4;
    g.beginPath();
    g.roundRect(px, 224, 34, 30, 4);
    g.fill();
    g.stroke();
    g.fillStyle = dk;
    g.beginPath();
    g.roundRect(px - 2, 220, 38, 10, 3);
    g.fill();
    g.stroke();
    // Pocket stitch
    g.strokeStyle = 'rgba(240,168,48,0.65)';
    g.lineWidth = 1;
    g.setLineDash([2.5, 2.5]);
    g.beginPath();
    g.moveTo(px + 2, 249);
    g.lineTo(px + 32, 249);
    g.stroke();
    g.setLineDash([]);
  }
  // Tiny red/amber pencil peeking out of Pip's right pocket
  g.fillStyle = '#E05232';
  g.strokeStyle = L;
  g.lineWidth = 1.6;
  g.beginPath();
  g.roundRect(171, 206, 6, 18, 2);
  g.fill();
  g.stroke();

  // Utility belt at hip
  g.fillStyle = '#3B281B';
  g.strokeStyle = L;
  g.lineWidth = 2.6;
  g.beginPath();
  g.roundRect(62, 282, 132, 13, 3);
  g.fill();
  g.stroke();
  g.fillStyle = '#E6B84C';
  g.beginPath();
  g.roundRect(118, 280, 20, 17, 3);
  g.fill();
  g.stroke();

  // Signature mustard-amber scarf wrapped high at neck + trailing tail on viewer's left
  g.fillStyle = accDk;
  g.strokeStyle = L;
  g.lineWidth = 3.2;
  g.beginPath();
  g.moveTo(86, 198);
  g.quadraticCurveTo(78, 226, 86, 254);
  g.lineTo(106, 249);
  g.quadraticCurveTo(100, 224, 106, 198);
  g.closePath();
  g.fill();
  g.stroke();
  // Scarf fringe
  g.strokeStyle = L;
  g.lineWidth = 2;
  for (let i = 0; i < 4; i++) {
    g.beginPath();
    g.moveTo(88 + i * 5, 252 - i * 1.1);
    g.lineTo(86 + i * 5.2, 263 - i * 1.1);
    g.stroke();
  }
  // Scarf neck wrap
  g.fillStyle = acc;
  g.strokeStyle = L;
  g.lineWidth = 3.6;
  g.beginPath();
  g.moveTo(84, 182);
  g.quadraticCurveTo(128, 172, 172, 182);
  g.quadraticCurveTo(176, 197, 166, 206);
  g.quadraticCurveTo(128, 214, 90, 206);
  g.quadraticCurveTo(80, 197, 84, 182);
  g.closePath();
  g.fill();
  g.stroke();
  // Soft knit rib stripes on scarf
  g.strokeStyle = 'rgba(130,68,12,0.42)';
  g.lineWidth = 2;
  for (let x = 96; x <= 160; x += 10) {
    g.beginPath();
    g.moveTo(x, 180);
    g.quadraticCurveTo(x + 2, 194, x - 1, 208);
    g.stroke();
  }
}

export function pipHat(g: CanvasRenderingContext2D, s: CharSpec, hx: number, hy: number, L: string): boolean {
  if ((s.hat as string) !== 'pipbeanie') return false;
  const hc = s.hatCol ?? '#E06D22'; // burnt-amber hero marker
  const dk = shade(hc, 0.72);
  const lt = shade(hc, 1.18);
  g.lineCap = 'round';
  g.lineJoin = 'round';

  // Knit crown dome
  const dome = () => {
    g.beginPath();
    g.moveTo(hx - 78, hy - 54);
    g.bezierCurveTo(hx - 88, hy - 142, hx + 86, hy - 148, hx + 78, hy - 54);
    g.closePath();
  };
  g.fillStyle = hc;
  g.strokeStyle = L;
  g.lineWidth = 6.5;
  dome();
  g.fill();
  g.stroke();

  g.save();
  dome();
  g.clip();
  // Subtle ribbed knitting lines
  g.strokeStyle = 'rgba(110,42,8,0.28)';
  g.lineWidth = 3;
  for (let x = -66; x <= 66; x += 16) {
    g.beginPath();
    g.moveTo(hx + x, hy - 142);
    g.quadraticCurveTo(hx + x * 1.15, hy - 96, hx + x * 1.05, hy - 52);
    g.stroke();
  }
  // Warm crown highlight
  g.fillStyle = 'rgba(255,235,190,0.28)';
  g.beginPath();
  g.ellipse(hx - 24, hy - 114, 24, 18, -0.3, 0, Math.PI * 2);
  g.fill();
  g.restore();

  // Folded cuff rim
  g.fillStyle = dk;
  g.strokeStyle = L;
  g.lineWidth = 6;
  g.beginPath();
  g.moveTo(hx - 84, hy - 68);
  g.quadraticCurveTo(hx, hy - 84, hx + 84, hy - 68);
  g.quadraticCurveTo(hx + 88, hy - 44, hx + 80, hy - 36);
  g.quadraticCurveTo(hx, hy - 50, hx - 80, hy - 36);
  g.quadraticCurveTo(hx - 88, hy - 44, hx - 84, hy - 68);
  g.closePath();
  g.fill();
  g.stroke();

  // Cuff rib ticks
  g.strokeStyle = 'rgba(90,32,6,0.35)';
  g.lineWidth = 2.4;
  for (let x = -66; x <= 66; x += 12) {
    g.beginPath();
    g.moveTo(hx + x, hy - 74);
    g.lineTo(hx + x, hy - 42);
    g.stroke();
  }

  // Goggle leather strap across cuff
  g.fillStyle = '#3B281B';
  g.strokeStyle = L;
  g.lineWidth = 3;
  g.beginPath();
  g.roundRect(hx - 82, hy - 68, 164, 16, 4);
  g.fill();
  g.stroke();

  // Twin brass inventor goggles resting on the beanie (iconic hero silhouette!)
  for (const side of [-1, 1]) {
    const gx = hx + side * 32;
    const gy = hy - 62;
    g.fillStyle = '#D9A438';
    g.strokeStyle = L;
    g.lineWidth = 5;
    g.beginPath();
    g.arc(gx, gy, 24, 0, Math.PI * 2);
    g.fill();
    g.stroke();
    // Cyan-teal glass lens
    g.fillStyle = '#6CCCE6';
    g.lineWidth = 3;
    g.beginPath();
    g.arc(gx, gy, 17, 0, Math.PI * 2);
    g.fill();
    g.stroke();
    // Crisp specular pill highlight
    g.fillStyle = 'rgba(255,255,255,0.78)';
    g.beginPath();
    g.ellipse(gx - 6, gy - 6, 5.5, 3.2, -0.6, 0, Math.PI * 2);
    g.fill();
  }
  // Center leather bridge between goggles
  g.fillStyle = '#3B281B';
  g.strokeStyle = L;
  g.lineWidth = 3;
  g.beginPath();
  g.roundRect(hx - 10, hy - 68, 20, 11, 3);
  g.fill();
  g.stroke();

  // Small bright top pom/tab highlight
  g.fillStyle = lt;
  g.strokeStyle = L;
  g.lineWidth = 4.5;
  g.beginPath();
  g.arc(hx, hy - 140, 13, 0, Math.PI * 2);
  g.fill();
  g.stroke();
  return true;
}
