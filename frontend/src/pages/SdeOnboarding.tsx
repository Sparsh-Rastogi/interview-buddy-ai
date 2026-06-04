import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { ArrowLeft, ArrowRight, CheckCircle, ChevronDown, ChevronUp } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Checkbox } from '@/components/ui/checkbox';
import { Input } from '@/components/ui/input';
import ResumeUploader from '@/components/onboarding/ResumeUploader';
import DifficultySlider from '@/components/onboarding/DifficultySlider';
import WeightSlider from '@/components/sde/WeightSlider';
import { useInterviewStore } from '@/store/interviewStore';
import type { CoreCsTopic, SdeWeightConfig } from '@/types';
import { normalizeWeightChange, weightTotal, type WeightKey } from '@/utils/normalizeWeights';

const durations = [15, 30, 45];
const coreOptions: { id: CoreCsTopic; label: string }[] = [
  { id: 'OS', label: 'Operating Systems' },
  { id: 'OOPS', label: 'OOPs' },
  { id: 'DBMS', label: 'DBMS' },
  { id: 'System Design', label: 'System Design' },
];

const defaultWeights: SdeWeightConfig = {
  projects: 25,
  dsa: 25,
  coreCs: 25,
  subjectivity: 25,
  coreCsTopics: ['OS', 'OOPS', 'DBMS', 'System Design'],
};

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
  const [resumeError, setResumeError] = useState(false);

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

  const clampQuestions = (n: number) => Math.min(50, Math.max(3, Math.round(n) || 3));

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
    <div className="flex min-h-screen items-center justify-center bg-background px-6 gradient-subtle">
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
              {s < 3 && (
                <div className={`h-px w-8 ${step > s ? 'bg-primary' : 'bg-border'}`} />
              )}
            </div>
          ))}
          <span className="ml-3 text-xs text-muted-foreground">Step {step} of 3</span>
        </div>

        <div className="rounded-lg border border-border bg-card p-6 animate-fade-in">
          {step === 1 && (
            <div>
              <h2 className="text-lg font-semibold text-foreground">Resume</h2>
              <p className="mt-1 text-sm text-muted-foreground">
                Used for project-depth questions when Projects weight is high.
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
                Sliders always total 100%. Higher % = more questions from that area.
              </p>

              <div className="mt-6 space-y-5">
                <WeightSlider
                  label="Projects"
                  description="Experience, ownership, trade-offs"
                  value={weights.projects}
                  onChange={(v) => setWeight('projects', v)}
                />
                <WeightSlider
                  label="DSA"
                  description="Data structures & algorithms"
                  value={weights.dsa}
                  onChange={(v) => setWeight('dsa', v)}
                />
                <WeightSlider
                  label="Core CS"
                  description="Split across selected areas below"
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
                <WeightSlider
                  label="Subjectivity"
                  description="Behavioral & motivation"
                  value={weights.subjectivity}
                  onChange={(v) => setWeight('subjectivity', v)}
                />
                <p className="text-xs font-medium text-foreground">
                  Total: {weightTotal(weights)}%
                </p>
                <div>
                  <label className="mb-2 block text-sm font-medium text-foreground">
                    Number of questions
                  </label>
                  <Input
                    type="number"
                    min={3}
                    max={50}
                    value={numQuestions}
                    onChange={(e) => setNumQuestions(clampQuestions(Number(e.target.value)))}
                    className="max-w-[120px]"
                  />
                  <p className="mt-1 text-xs text-muted-foreground">Between 3 and 50</p>
                </div>
                <div>
                  <label className="mb-2 block text-sm font-medium text-foreground">Difficulty</label>
                  <DifficultySlider value={difficulty} onChange={setDifficulty} />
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
                  <span className="text-muted-foreground">Subjectivity</span>
                  <span>{weights.subjectivity}%</span>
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
