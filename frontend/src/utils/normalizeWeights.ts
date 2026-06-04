import type { SdeWeightConfig } from '@/types';

export type WeightKey = 'projects' | 'dsa' | 'coreCs' | 'subjectivity';

const KEYS: WeightKey[] = ['projects', 'dsa', 'coreCs', 'subjectivity'];

/** Adjust one slider and redistribute the other three so the total stays 100%. */
export function normalizeWeightChange(
  weights: SdeWeightConfig,
  changed: WeightKey,
  newValue: number
): SdeWeightConfig {
  const clamped = Math.min(100, Math.max(0, Math.round(newValue)));
  const others = KEYS.filter((k) => k !== changed);
  const remainder = 100 - clamped;
  const otherSum = others.reduce((s, k) => s + weights[k], 0);

  const next: SdeWeightConfig = { ...weights, [changed]: clamped };

  if (remainder <= 0) {
    others.forEach((k) => {
      next[k] = 0;
    });
    return next;
  }

  if (otherSum === 0) {
    const each = Math.floor(remainder / others.length);
    let allocated = 0;
    others.forEach((k, i) => {
      const v =
        i === others.length - 1 ? remainder - allocated : each;
      next[k] = v;
      allocated += v;
    });
  } else {
    let allocated = 0;
    others.forEach((k, i) => {
      if (i === others.length - 1) {
        next[k] = remainder - allocated;
      } else {
        const v = Math.round((weights[k] / otherSum) * remainder);
        next[k] = v;
        allocated += v;
      }
    });
  }

  const sum = KEYS.reduce((s, k) => s + next[k], 0);
  if (sum !== 100) {
    const fixKey = others[others.length - 1];
    next[fixKey] = Math.min(100, Math.max(0, next[fixKey] + (100 - sum)));
  }

  return next;
}

export function weightTotal(weights: Pick<SdeWeightConfig, WeightKey>): number {
  return KEYS.reduce((s, k) => s + weights[k], 0);
}
