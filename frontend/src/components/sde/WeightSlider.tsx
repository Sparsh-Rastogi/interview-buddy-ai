import { Slider } from '@/components/ui/slider';
import { Input } from '@/components/ui/input';

interface WeightSliderProps {
  label: string;
  description?: string;
  value: number;
  onChange: (value: number) => void;
}

const WeightSlider = ({ label, description, value, onChange }: WeightSliderProps) => {
  const clamp = (n: number) => Math.min(100, Math.max(0, n));

  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between gap-4">
        <div>
          <p className="text-sm font-medium text-foreground">{label}</p>
          {description && (
            <p className="text-xs text-muted-foreground">{description}</p>
          )}
        </div>
        <div className="flex items-center gap-1">
          <Input
            type="number"
            min={0}
            max={100}
            value={value}
            onChange={(e) => onChange(clamp(Number(e.target.value) || 0))}
            className="h-8 w-16 text-right text-sm"
          />
          <span className="text-xs text-muted-foreground">%</span>
        </div>
      </div>
      <Slider
        value={[value]}
        onValueChange={([v]) => onChange(v)}
        max={100}
        step={5}
      />
    </div>
  );
};

export default WeightSlider;
