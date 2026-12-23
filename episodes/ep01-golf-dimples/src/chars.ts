// Recurring series cast for "Looks Stupid. Works." (Wiggy Kiwi / @wiggykiwi)
// Hero marker (exclusive to Kiggy — NEVER used on NPCs):
//   spiky golden-blonde hair (#F5D245), forest-green & lime varsity jacket (#1E6B38 / #92C96B)
//   with kiwi slice patch, blue jeans (#2D558A), black-and-white sneakers.
//   Adapted to 2.5D Hybrid style from assets/references/kiggy_reference.jpg.
import { CharSpec } from './draw';

const BASE = {
  eyes: 'half',
  mouth: 'smirk',
  brow: 0.1,
  armL: 0.28,
  armR: 0.28,
  legL: 0.04,
  legR: -0.04,
  bendL: 22,
  bendR: 22,
} as const;

export const PIP: CharSpec = {
  ...BASE,
  coat: '#1E6B38',
  trousers: '#2D558A',
  accent: '#92C96B',
  outfit: 'pip',
  hat: 'pipbeanie',
  hatCol: '#F5D245',
  boots: true,
  headShape: 'bean',
  headTilt: 0.05,
  bodyShape: 'barrel',
};
export const KIGGY = PIP;
