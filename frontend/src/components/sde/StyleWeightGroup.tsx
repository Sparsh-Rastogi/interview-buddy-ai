import WeightSlider from '@/components/sde/WeightSlider';
import type { StyleWeightKey, StyleWeights } from '@/types';
import { normalizeStyleWeightChange } from '@/utils/normalizeStyleWeights';

interface StyleWeightGroupProps {
  label: string;
  weights: StyleWeights;
  onChange: (weights: StyleWeights) => void;
  compact?: boolean;
}

const labels: Record<StyleWeightKey, string> = {
  objective: 'Objective',
  subjective: 'Subjective',
  elaborative: 'Elaborative',
};

const StyleWeightGroup = ({ label, weights, onChange, compact }: StyleWeightGroupProps) => {
  const set = (key: StyleWeightKey, v: number) => {
    onChange(normalizeStyleWeightChange(weights, key, v));
  };

  return (
    <div className={compact ? 'space-y-2' : 'space-y-3 rounded-md border border-border bg-muted/10 p-3'}>
      {!compact && <p className="text-sm font-medium text-foreground">{label}</p>}
      {compact && <p className="text-xs font-medium text-muted-foreground">{label}</p>}
      {(Object.keys(labels) as StyleWeightKey[]).map((key) => (
        <WeightSlider
          key={key}
          label={labels[key]}
          value={weights[key]}
          onChange={(v) => set(key, v)}
        />
      ))}
    </div>
  );
};

export default StyleWeightGroup;
