// KIGGY KIT: recurring host costume for Wiggy Kiwi (@wiggykiwi).
// Current clothing direction: dark green varsity jacket, cream sleeves,
// white T-shirt with a kiwi logo, dark charcoal/brown trousers, green/white sneakers.
// Hair/cap geometry remains tied to the latest master reference; never add a leaf.
import type { CharSpec } from './draw';

export const isPip = (s: CharSpec) => (s.outfit as string) === 'pip' || (s.outfit as string) === 'kiggy';

const shade = (hex: string, k: number) => {
  const n = parseInt(hex.slice(1), 16);
  const f = (v: number) => Math.max(0, Math.min(255, Math.round(v * k)));
  return '#' + [f((n >> 16) & 255), f((n >> 8) & 255), f(n & 255)].map((v) => v.toString(16).padStart(2, '0')).join('');
};

export function pipBody(g: CanvasRenderingContext2D, s: CharSpec, L: string) {
  const bodyGreen = s.coat || '#1E6B38'; // forest-green varsity body
  const dk = shade(bodyGreen, 0.72);
  const lime = s.accent || '#F5F4EE'; // cream varsity sleeves
  const limeDk = shade(lime, 0.78);
  g.lineCap = 'round';
  g.lineJoin = 'round';

  // Cream varsity shoulder/sleeve panels flanking the forest-green torso
  for (const [sx, dir] of [[58, -1], [178, 1]] as [number, number][]) {
    g.fillStyle = lime;
    g.strokeStyle = L;
    g.lineWidth = 3.2;
    g.beginPath();
    g.roundRect(sx, 186, 22, 92, 9);
    g.fill();
    g.stroke();
    // Subtle inner sleeve shade
    g.fillStyle = limeDk;
    g.fillRect(dir < 0 ? sx + 14 : sx + 3, 194, 5, 76);
  }

  // Striped varsity V-neck collar (cream + forest green)
  g.fillStyle = '#F5F4EE';
  g.strokeStyle = L;
  g.lineWidth = 3.2;
  g.beginPath();
  g.moveTo(98, 178);
  g.lineTo(128, 208);
  g.lineTo(158, 178);
  g.lineTo(148, 174);
  g.lineTo(128, 194);
  g.lineTo(108, 174);
  g.closePath();
  g.fill();
  g.stroke();
  g.strokeStyle = bodyGreen;
  g.lineWidth = 2.6;
  g.beginPath();
  g.moveTo(104, 177);
  g.lineTo(128, 201);
  g.lineTo(152, 177);
  g.stroke();

  // Open jacket reveals the white T-shirt underneath.
  g.fillStyle = '#FBFAF4';
  g.strokeStyle = L;
  g.lineWidth = 2.4;
  g.beginPath();
  g.moveTo(108, 190);
  g.lineTo(128, 210);
  g.lineTo(148, 190);
  g.lineTo(151, 278);
  g.lineTo(105, 278);
  g.closePath();
  g.fill();
  g.stroke();

  // Angled varsity welt pockets with light-lime trim
  for (const [x1, y1, x2, y2] of [[80, 260, 102, 248], [176, 260, 154, 248]] as [number, number, number, number][]) {
    g.strokeStyle = L;
    g.lineWidth = 8;
    g.beginPath();
    g.moveTo(x1, y1);
    g.lineTo(x2, y2);
    g.stroke();
    g.strokeStyle = lime;
    g.lineWidth = 4;
    g.beginPath();
    g.moveTo(x1, y1);
    g.lineTo(x2, y2);
    g.stroke();
  }

  // Small kiwi logo sits on the white T-shirt, not as a large jacket patch.
  const kx = 143;
  const ky = 232;
  g.fillStyle = '#83BE3F';
  g.strokeStyle = L;
  g.lineWidth = 2;
  g.beginPath();
  g.arc(kx, ky, 9, 0, Math.PI * 2);
  g.fill();
  g.stroke();
  g.fillStyle = '#F5F4EE';
  g.beginPath();
  g.arc(kx, ky, 3, 0, Math.PI * 2);
  g.fill();
  g.fillStyle = '#1E1A14';
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * Math.PI * 2;
    g.beginPath();
    g.arc(kx + Math.cos(a) * 5.5, ky + Math.sin(a) * 5.5, 0.9, 0, Math.PI * 2);
    g.fill();
  }

  // Striped varsity rib waistband (cream + forest green stripes)
  g.fillStyle = '#F5F4EE';
  g.strokeStyle = L;
  g.lineWidth = 2.8;
  g.beginPath();
  g.roundRect(62, 281, 132, 16, 4);
  g.fill();
  g.stroke();
  g.fillStyle = bodyGreen;
  g.fillRect(65, 286, 126, 3.2);
  g.fillRect(65, 291, 126, 3.0);
}

export function pipHat(g: CanvasRenderingContext2D, s: CharSpec, hx: number, hy: number, L: string): boolean {
  if ((s.hat as string) !== 'pipbeanie' && (s.hat as string) !== 'kiggyhair') return false;
  const rawHairCol = (s.hatCol || '').trim().toLowerCase();
  const forbiddenHairColors = new Set(['#1e6b38', '#92c96b', '#83be3f']);
  const gold = !rawHairCol || forbiddenHairColors.has(rawHairCol) ? '#F5D245' : s.hatCol!; // spiky golden-blonde hero hair
  const dk = shade(gold, 0.78);
  const hi = '#FFF2A8';
  g.lineCap = 'round';
  g.lineJoin = 'round';

  // Legacy hair painter retained temporarily; replace its silhouette/colors only from the latest master image. Never add a leaf.
  const hairPath = () => {
    g.beginPath();
    g.moveTo(hx - 78, hy - 26);
    g.quadraticCurveTo(hx - 90, hy - 74, hx - 74, hy - 110);
    g.lineTo(hx - 82, hy - 122);
    g.lineTo(hx - 54, hy - 118);
    g.lineTo(hx - 40, hy - 146);
    g.lineTo(hx - 14, hy - 124);
    g.lineTo(hx + 16, hy - 156);
    g.lineTo(hx + 34, hy - 124);
    g.lineTo(hx + 66, hy - 142);
    g.lineTo(hx + 60, hy - 108);
    g.lineTo(hx + 88, hy - 108);
    g.lineTo(hx + 76, hy - 78);
    g.quadraticCurveTo(hx + 88, hy - 52, hx + 76, hy - 24);
    // Clean jagged forehead fringe so expressive brows/eyes stay wide open
    g.quadraticCurveTo(hx + 60, hy - 58, hx + 38, hy - 68);
    g.lineTo(hx + 22, hy - 54);
    g.lineTo(hx + 2, hy - 72);
    g.lineTo(hx - 22, hy - 56);
    g.lineTo(hx - 44, hy - 72);
    g.quadraticCurveTo(hx - 62, hy - 58, hx - 78, hy - 26);
    g.closePath();
  };

  g.fillStyle = gold;
  g.strokeStyle = L;
  g.lineWidth = 6.2;
  hairPath();
  g.fill();
  g.stroke();

  g.save();
  hairPath();
  g.clip();
  // Warm golden lower shadow band
  g.fillStyle = dk;
  g.fillRect(hx - 90, hy - 86, 180, 68);
  // Bright sunlit top wave
  g.fillStyle = gold;
  g.beginPath();
  g.ellipse(hx - 6, hy - 116, 86, 42, -0.08, 0, Math.PI * 2);
  g.fill();
  // Glossy hair highlight ribbons
  g.fillStyle = hi;
  g.beginPath();
  g.ellipse(hx - 14, hy - 118, 30, 11, -0.18, 0, Math.PI * 2);
  g.fill();
  g.beginPath();
  g.ellipse(hx + 34, hy - 112, 18, 7, 0.25, 0, Math.PI * 2);
  g.fill();
  // Crisp spike strand ticks
  g.strokeStyle = shade(gold, 0.62);
  g.lineWidth = 2.4;
  g.beginPath();
  g.moveTo(hx - 32, hy - 96);
  g.quadraticCurveTo(hx - 20, hy - 116, hx - 10, hy - 122);
  g.moveTo(hx + 8, hy - 98);
  g.quadraticCurveTo(hx + 22, hy - 122, hx + 30, hy - 134);
  g.stroke();
  g.restore();

  return true;
}
