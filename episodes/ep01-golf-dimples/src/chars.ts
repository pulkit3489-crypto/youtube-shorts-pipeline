// Recurring series cast for "Looks Stupid. Works."
// Hero marker: Pip's burnt-amber knit beanie with twin brass goggles + bright mustard scarf.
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
  coat: '#1D4E5F',
  trousers: '#232B34',
  accent: '#F0A830',
  outfit: 'pip',
  hat: 'pipbeanie',
  hatCol: '#E06D22',
  boots: true,
  headShape: 'bean',
  headTilt: 0.05,
  bodyShape: 'barrel',
};
