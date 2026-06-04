import axios, { AxiosInstance, AxiosResponse } from 'axios';
import type { CandidateProfile, EvaluationResult, RoadmapWeek, TopicStatus } from '@/types';

const api: AxiosInstance = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  headers: { 'Content-Type': 'application/json' },
});

api.interceptors.response.use(
  (res) => res,
  (error) => {
    const message = error.response?.data?.detail ?? error.message ?? 'Unknown error';
    return Promise.reject(new Error(message));
  }
);

interface UploadResumeResponse {
  session_id: string;
}

interface SdeStartResponse {
  session_id: string;
  first_question: string;
  topic: string;
  subtopic: string;
}

interface SdeAnswerResponse {
  next_question: string | null;
  is_done: boolean;
  topic: string | null;
  subtopic: string | null;
}

async function uploadResume(file: File): Promise<string> {
  const formData = new FormData();
  formData.append('file', file);
  const res: AxiosResponse<{ session_id: string }> = await api.post(
    '/api/resume/upload',
    formData,
    { headers: { 'Content-Type': 'multipart/form-data' } }
  );
  return res.data.session_id;
}

async function startSdeInterview(
  sessionId: string,
  profile: CandidateProfile,
  numQuestions: number
): Promise<SdeStartResponse> {
  const w = profile.sdeWeights!;
  const res: AxiosResponse<SdeStartResponse> = await api.post('/api/sde-interview/start', {
    session_id: sessionId,
    difficulty: profile.difficulty,
    duration: profile.duration,
    num_questions: numQuestions,
    projects_weight: w.projects,
    dsa_weight: w.dsa,
    core_cs_weight: w.coreCs,
    subjectivity_weight: w.subjectivity,
    core_cs_topics: w.coreCsTopics,
  });
  return res.data;
}

async function sendSdeAnswer(sessionId: string, answer: string): Promise<SdeAnswerResponse> {
  const res: AxiosResponse<SdeAnswerResponse> = await api.post('/api/sde-interview/answer', {
    session_id: sessionId,
    answer,
  });
  return res.data;
}

export async function startSdeSession(
  profile: CandidateProfile
): Promise<{ sessionId: string; firstQuestion: string; topic: string; subtopic: string }> {
  if (!profile.resumeFile) {
    throw new Error('Resume required for SDE interview.');
  }
  if (!profile.sdeWeights) {
    throw new Error('SDE weight configuration missing.');
  }

  const session_id = await uploadResume(profile.resumeFile);
  const numQuestions = Math.min(50, Math.max(3, profile.numQuestions ?? 12));
  const { first_question, topic, subtopic } = await startSdeInterview(session_id, profile, numQuestions);

  return {
    sessionId: session_id,
    firstQuestion: first_question,
    topic,
    subtopic,
  };
}

export async function sendSdeMessage(
  sessionId: string,
  message: string
): Promise<{
  reply: string;
  shouldEnd: boolean;
  topic: string | null;
  subtopic: string | null;
}> {
  const { next_question, is_done, topic, subtopic } = await sendSdeAnswer(sessionId, message);
  return {
    reply: next_question ?? 'That wraps up our session. Great work!',
    shouldEnd: is_done,
    topic,
    subtopic,
  };
}

export async function endSdeSession(
  sessionId: string
): Promise<{ evaluation: EvaluationResult; roadmap: RoadmapWeek[] }> {
  await api.post('/api/interview/end', { session_id: sessionId });

  const [evalRes, roadRes] = await Promise.all([
    api.get<{ evaluation: EvaluationResult }>(`/api/evaluation/${sessionId}`),
    api.get<{ roadmap: RoadmapWeek[] }>(`/api/roadmap/${sessionId}`),
  ]);

  return {
    evaluation: evalRes.data.evaluation,
    roadmap: roadRes.data.roadmap,
  };
}

export type { TopicStatus };
