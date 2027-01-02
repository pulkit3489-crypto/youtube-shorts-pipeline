// Recurring series cast for "Looks Stupid. Works." (Wiggy Kiwi / @wiggykiwi)
// Hero marker (exclusive to Kiggy — NEVER used on NPCs):
//   dark green varsity jacket, cream sleeves, white kiwi-logo T-shirt,
//   dark charcoal/brown trousers, green-and-white sneakers.
//   Hair and cap must match the latest master image; no leaf.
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
  trousers: '#343238',
  accent: '#F5F4EE',
  outfit: 'pip',
  hat: 'pipbeanie',
  hatCol: '#F5D245',
  boots: true,
  headShape: 'bean',
  headTilt: 0.05,
  bodyShape: 'barrel',
};
export const KIGGY = PIP;
