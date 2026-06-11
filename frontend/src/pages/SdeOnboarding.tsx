import { useMemo, useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { ArrowLeft, ArrowRight, CheckCircle, ChevronDown, ChevronUp } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Checkbox } from '@/components/ui/checkbox';
import { Input } from '@/components/ui/input';
import ResumeUploader from '@/components/onboarding/ResumeUploader';
import DifficultySlider from '@/components/onboarding/DifficultySlider';
import WeightSlider from '@/components/sde/WeightSlider';
import StyleWeightGroup from '@/components/sde/StyleWeightGroup';
import { useInterviewStore } from '@/store/interviewStore';
import type { CoreCsTopic, SdeTopicKey, SdeWeightConfig } from '@/types';
import { normalizeWeightChange, weightTotal, type WeightKey } from '@/utils/normalizeWeights';
import { DEFAULT_STYLE_WEIGHTS } from '@/utils/normalizeStyleWeights';

const durations = [15, 30, 45];
const coreOptions: { id: CoreCsTopic; label: string }[] = [
  { id: 'OS', label: 'Operating Systems' },
  { id: 'OOPS', label: 'OOPs' },
  { id: 'DBMS', label: 'DBMS' },
  { id: 'System Design', label: 'System Design' },
];

const defaultWeights: SdeWeightConfig = {
  projects: 34,
  dsa: 33,
  coreCs: 33,
  coreCsTopics: ['OS', 'OOPS', 'DBMS', 'System Design'],
  defaultStyleWeights: { ...DEFAULT_STYLE_WEIGHTS },
  topicStyleWeights: {},
};

function activeTopics(weights: SdeWeightConfig): SdeTopicKey[] {
  const topics: SdeTopicKey[] = [];
  if (weights.projects > 0) topics.push('Projects');
  if (weights.dsa > 0) topics.push('DSA');
  weights.coreCsTopics.forEach((t) => {
    if (weights.coreCs > 0) topics.push(t);
  });
  return topics;
}

const SdeOnboarding = () => {
  const navigate = useNavigate();
  const setCandidateProfile = useInterviewStore((s) => s.setCandidateProfile);

  const [step, setStep] = useState(1);
  const [file, setFile] = useState<File | null>(null);
  const [difficulty, setDifficulty] = useState<'easy' | 'medium' | 'hard'>('medium');
  const [duration, setDuration] = useState(30);
  const [numQuestions, setNumQuestions] = useState(12);
  const [weights, setWeights] = useState<SdeWeightConfig>(defaultWeights);
  const [coreOpen, setCoreOpen] = useState(true);
  const [advancedOpen, setAdvancedOpen] = useState(false);
  const [resumeError, setResumeError] = useState(false);

  const topics = useMemo(() => activeTopics(weights), [weights]);

  const setWeight = (key: WeightKey, v: number) => {
    setWeights((w) => normalizeWeightChange(w, key, v));
  };

  const toggleCoreTopic = (topic: CoreCsTopic) => {
    setWeights((w) => {
      const has = w.coreCsTopics.includes(topic);
      const coreCsTopics = has
        ? w.coreCsTopics.filter((t) => t !== topic)
        : [...w.coreCsTopics, topic];
      return { ...w, coreCsTopics };
    });
  };

  const setTopicStyle = (topic: SdeTopicKey, styleWeights: SdeWeightConfig['defaultStyleWeights']) => {
    setWeights((w) => ({
      ...w,
      topicStyleWeights: { ...w.topicStyleWeights, [topic]: styleWeights },
    }));
  };

  const clearTopicStyle = (topic: SdeTopicKey) => {
    setWeights((w) => {
      const next = { ...w.topicStyleWeights };
      delete next[topic];
      return { ...w, topicStyleWeights: next };
    });
  };

  const clampQuestions = (n: number) => Math.min(50, Math.max(10, Math.round(n) || 10));

  const handleStart = () => {
    setCandidateProfile({
      resumeFile: file,
      targetRole: 'Software Development Engineer',
      difficulty,
      skills: [],
      duration,
      numQuestions: clampQuestions(numQuestions),
      interviewMode: 'sde',
      sdeWeights: weights,
    });
    navigate('/sde-interview');
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-background px-6 py-10 gradient-subtle">
      <div className="w-full max-w-lg">
        <div className="mb-4 flex items-center justify-between">
          <Link to="/" className="text-xs text-muted-foreground hover:text-foreground">
            ← Home
          </Link>
          <span className="text-xs font-medium text-primary">SDE Interview</span>
        </div>

        <div className="mb-8 flex items-center gap-2">
          {[1, 2, 3].map((s) => (
            <div key={s} className="flex items-center gap-2">
              <div
                className={`flex h-7 w-7 items-center justify-center rounded-full text-xs font-medium ${
                  step >= s ? 'bg-primary text-primary-foreground' : 'bg-secondary text-muted-foreground'
                }`}
              >
                {step > s ? <CheckCircle className="h-4 w-4" /> : s}
              </div>
              {s < 3 && <div className={`h-px w-8 ${step > s ? 'bg-primary' : 'bg-border'}`} />}
            </div>
          ))}
          <span className="ml-3 text-xs text-muted-foreground">Step {step} of 3</span>
        </div>

        <div className="rounded-lg border border-border bg-card p-6 animate-fade-in">
          {step === 1 && (
            <div>
              <h2 className="text-lg font-semibold text-foreground">Resume</h2>
              <p className="mt-1 text-sm text-muted-foreground">
                Required for Projects questions (no JSON bank — questions come from your resume).
              </p>
              <div className="mt-6">
                <ResumeUploader
                  file={file}
                  onFileChange={(f) => {
                    setFile(f);
                    setResumeError(false);
                  }}
                />
              </div>
              {resumeError && (
                <p className="mt-3 text-sm text-destructive">Upload a resume to continue.</p>
              )}
            </div>
          )}

          {step === 2 && (
            <div>
              <h2 className="text-lg font-semibold text-foreground">Topic weightage</h2>
              <p className="mt-1 text-sm text-muted-foreground">
                Topic sliders total 100%. Question style defaults: Objective 50%, Subjective 25%, Elaborative 25%.
              </p>

              <div className="mt-6 space-y-5">
                <WeightSlider
                  label="Projects"
                  description="From resume — experience & ownership"
                  value={weights.projects}
                  onChange={(v) => setWeight('projects', v)}
                />
                <WeightSlider
                  label="DSA"
                  value={weights.dsa}
                  onChange={(v) => setWeight('dsa', v)}
                />
                <WeightSlider
                  label="Core CS"
                  description="Split across selected areas"
                  value={weights.coreCs}
                  onChange={(v) => setWeight('coreCs', v)}
                />
                <div className="rounded-md border border-border bg-muted/20 p-3">
                  <button
                    type="button"
                    className="flex w-full items-center justify-between text-sm font-medium text-foreground"
                    onClick={() => setCoreOpen(!coreOpen)}
                  >
                    Core CS topics
                    {coreOpen ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
                  </button>
                  {coreOpen && (
                    <div className="mt-3 grid gap-2 sm:grid-cols-2">
                      {coreOptions.map((opt) => (
                        <label
                          key={opt.id}
                          className="flex cursor-pointer items-center gap-2 text-sm text-foreground"
                        >
                          <Checkbox
                            checked={weights.coreCsTopics.includes(opt.id)}
                            onCheckedChange={() => toggleCoreTopic(opt.id)}
                          />
                          {opt.label}
                        </label>
                      ))}
                    </div>
                  )}
                  {weights.coreCs > 0 && weights.coreCsTopics.length === 0 && (
                    <p className="mt-2 text-xs text-destructive">Select at least one Core CS topic.</p>
                  )}
                </div>
                <p className="text-xs font-medium text-foreground">Topic total: {weightTotal(weights)}%</p>

                <div>
                  <label className="mb-2 block text-sm font-medium text-foreground">Number of questions</label>
                  <Input
                    type="number"
                    min={10}
                    max={50}
                    value={numQuestions}
                    onChange={(e) => setNumQuestions(clampQuestions(Number(e.target.value)))}
                    className="max-w-[120px]"
                  />
                  <p className="mt-1 text-xs text-muted-foreground">Between 10 and 50</p>
                </div>

                <div>
                  <label className="mb-2 block text-sm font-medium text-foreground">Difficulty</label>
                  <DifficultySlider value={difficulty} onChange={setDifficulty} />
                  <p className="mt-1 text-xs text-muted-foreground">
                    Maps to easy / medium / hard cues inside each question style.
                  </p>
                </div>

                <div>
                  <label className="mb-2 block text-sm font-medium text-foreground">Duration</label>
                  <div className="flex gap-2">
                    {durations.map((d) => (
                      <button
                        key={d}
                        type="button"
                        onClick={() => setDuration(d)}
                        className={`rounded-md border px-4 py-2 text-sm ${
                          duration === d
                            ? 'border-primary bg-primary/10 text-foreground'
                            : 'border-border text-muted-foreground'
                        }`}
                      >
                        {d} min
                      </button>
                    ))}
                  </div>
                </div>

                <div className="rounded-md border border-border">
                  <button
                    type="button"
                    className="flex w-full items-center justify-between p-3 text-sm font-medium text-foreground"
                    onClick={() => setAdvancedOpen(!advancedOpen)}
                  >
                    Advanced — question style probability
                    {advancedOpen ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
                  </button>
                  {advancedOpen && (
                    <div className="space-y-4 border-t border-border p-3">
                      <StyleWeightGroup
                        label="Default (all topics)"
                        weights={weights.defaultStyleWeights}
                        onChange={(sw) => setWeights((w) => ({ ...w, defaultStyleWeights: sw }))}
                      />
                      {topics.map((topic) => {
                        const override = weights.topicStyleWeights[topic];
                        const usingDefault = !override;
                        return (
                          <div key={topic} className="space-y-2">
                            <div className="flex items-center justify-between">
                              <span className="text-xs text-muted-foreground">{topic}</span>
                              {!usingDefault && (
                                <button
                                  type="button"
                                  className="text-xs text-primary hover:underline"
                                  onClick={() => clearTopicStyle(topic)}
                                >
                                  Reset to default
                                </button>
                              )}
                            </div>
                            <StyleWeightGroup
                              label={topic}
                              compact
                              weights={override ?? weights.defaultStyleWeights}
                              onChange={(sw) => setTopicStyle(topic, sw)}
                            />
                          </div>
                        );
                      })}
                    </div>
                  )}
                </div>
              </div>
            </div>
          )}

          {step === 3 && (
            <div>
              <h2 className="text-lg font-semibold text-foreground">Confirm</h2>
              <div className="mt-6 space-y-2 rounded-md border border-border bg-muted/30 p-4 text-sm">
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Projects</span>
                  <span>{weights.projects}%</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">DSA</span>
                  <span>{weights.dsa}%</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Core CS</span>
                  <span>
                    {weights.coreCs}% — {weights.coreCsTopics.join(', ') || 'none'}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Style default</span>
                  <span>
                    Obj {weights.defaultStyleWeights.objective}% · Sub{' '}
                    {weights.defaultStyleWeights.subjective}% · Elab{' '}
                    {weights.defaultStyleWeights.elaborative}%
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Questions</span>
                  <span>{clampQuestions(numQuestions)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Difficulty</span>
                  <span className="capitalize">{difficulty}</span>
                </div>
              </div>
            </div>
          )}
        </div>

        <div className="mt-6 flex justify-between">
          {step > 1 ? (
            <Button variant="ghost" size="sm" onClick={() => setStep(step - 1)}>
              <ArrowLeft className="mr-1 h-4 w-4" /> Back
            </Button>
          ) : (
            <div />
          )}
          {step < 3 ? (
            <Button
              size="sm"
              onClick={() => {
                if (step === 1 && !file) {
                  setResumeError(true);
                  return;
                }
                if (step === 2 && weights.coreCs > 0 && weights.coreCsTopics.length === 0) {
                  return;
                }
                setStep(step + 1);
              }}
            >
              Next <ArrowRight className="ml-1 h-4 w-4" />
            </Button>
          ) : (
            <Button size="sm" onClick={handleStart}>
              Start SDE Interview <ArrowRight className="ml-1 h-4 w-4" />
            </Button>
          )}
        </div>
      </div>
    </div>
  );
};

export default SdeOnboarding;
