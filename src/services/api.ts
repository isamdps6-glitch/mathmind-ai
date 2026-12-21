/**
 * Centralised API service for MathMind AI.
 *
 * Every network interaction with the FastAPI backend goes through this module.
 * When `config.useMockData` is true (explicit demo mode or no configured backend),
 * the same functions resolve with clearly-labelled demonstration data so the
 * UI is fully functional offline. A slow live connection never switches to demo data.
 *
 * Backend endpoints this layer targets (all implemented by the FastAPI backend
 * in `backend/`):
 *   GET  /api/health
 *   GET  /api/dashboard/{student_id}
 *   GET  /api/questions
 *   GET  /api/next-question/{student_id}
 *   POST /api/attempts
 *   GET  /api/insights/{student_id}
 *   GET  /api/sessions/{student_id}
 *   GET  /api/research
 */

import { equalNumeric } from '@/lib/numeric'
import { config } from '@/config/env'
import { backendConnection } from './connection'
import type {
  AssessmentResult,
  Attempt,
  AttemptInput,
  AttemptResult,
  DashboardData,
  Difficulty,
  InsightsData,
  MasteryEstimate,
  PracticeSession,
  Question,
  ResearchData,
  TopicId,
} from '@/types'
import {
  MOCK_ASSESSMENT_RESULT,
  MOCK_DASHBOARD,
  MOCK_INSIGHTS,
  getDemoQuestions,
  MOCK_RESEARCH,
  MOCK_SESSIONS,
} from './mockData'

export class ApiError extends Error {
  constructor(
    message: string,
    public status?: number,
  ) {
    super(message)
    this.name = 'ApiError'
  }
}

/** Indicates whether responses currently originate from demonstration data. */
export const isMockMode = config.useMockData

function delay<T>(value: T, ms = 240): Promise<T> {
  return new Promise((resolve) => setTimeout(() => resolve(value), ms))
}

export async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const url = `${config.apiBaseUrl}${path}`
  let res: Response
  try {
    const send = path === '/api/health' ? fetch : backendConnection.run.bind(backendConnection)
    res = await send(url, {
      ...init,
      headers: {
        'Content-Type': 'application/json',
        // Only present when the backend enforces per-student auth.
        ...(config.studentToken ? { 'X-Student-Token': config.studentToken } : {}),
        ...(init?.headers ?? {}),
      },
    })
  } catch (err) {
    throw new ApiError(
      `Network error contacting ${url}: ${(err as Error).message}`,
    )
  }
  if (!res.ok) {
    if (res.status === 401 && config.studentToken && !['/api/auth/login','/api/auth/recover','/api/auth/register'].includes(path)) {
      window.dispatchEvent(new Event('mathmind-session-expired'))
    }
    const detail = await res.json().catch(() => null)
    throw new ApiError(typeof detail?.detail === 'string' ? detail.detail : `Request to ${path} failed (${res.status})`, res.status)
  }
  return (await res.json()) as T
}

// ---------------------------------------------------------------------------
// Health
// ---------------------------------------------------------------------------

export interface HealthStatus {
  status: 'ok' | 'degraded' | 'down'
  mock: boolean
}

export async function getHealth(): Promise<HealthStatus> {
  if (config.useMockData) {
    return delay({ status: 'ok', mock: true }, 120)
  }
  try {
    const res = await request<{ status: string }>('/api/health')
    return { status: (res.status as HealthStatus['status']) ?? 'ok', mock: false }
  } catch {
    return { status: 'down', mock: false }
  }
}

// ---------------------------------------------------------------------------
// Dashboard
// ---------------------------------------------------------------------------

export async function getDashboard(studentId: string): Promise<DashboardData> {
  if (config.useMockData) return delay(MOCK_DASHBOARD)
  return request<DashboardData>(`/api/dashboard/${studentId}`)
}

// ---------------------------------------------------------------------------
// Questions & adaptive selection
// ---------------------------------------------------------------------------

export interface NextQuestionOptions {
  /** Restrict selection to a topic (used by topic-focused practice). */
  topic?: TopicId
  subtopic?: string
  filter?: string
  /** Ids of questions already seen this session, to avoid immediate repeats. */
  excludeIds?: string[]
  /**
   * Current per-topic mastery estimates. Passed to the backend so the adaptive
   * engine can target weaknesses; also used by the local placeholder selector.
   */
  mastery?: MasteryEstimate[]
}

/**
 * Placeholder adaptive selector used only in mock mode.
 *
 * NOTE: This is a simple heuristic, NOT a trained adaptive engine. The real
 * selection logic (and Bayesian Knowledge Tracing) will live in the backend
 * and be exposed through GET /api/next-question/{student_id}. The heuristic
 * exists only so the Practice flow behaves plausibly offline.
 */
async function selectNextQuestionLocally(opts: NextQuestionOptions): Promise<Question> {
  const MOCK_QUESTIONS = await getDemoQuestions()
  const excluded = new Set(opts.excludeIds ?? [])
  let pool = MOCK_QUESTIONS.filter((q) => !excluded.has(q.id))
  if (pool.length === 0) pool = MOCK_QUESTIONS

  // Prefer the weakest topic (lowest mastery) when estimates are available.
  let targetTopic = opts.topic
  if (!targetTopic && opts.mastery && opts.mastery.length > 0) {
    targetTopic = [...opts.mastery].sort((a, b) => a.mastery - b.mastery)[0].topic
  }
  if (targetTopic) {
    const topicPool = pool.filter((q) => q.topic === targetTopic)
    if (topicPool.length > 0) pool = topicPool
  }

  // Scale difficulty to the student's mastery in the target topic.
  const topicMastery =
    opts.mastery?.find((m) => m.topic === targetTopic)?.mastery ?? 0.5
  const desired: Difficulty =
    topicMastery < 0.5 ? 'easy' : topicMastery < 0.75 ? 'medium' : 'hard'
  const byDifficulty = pool.filter((q) => q.difficulty === desired)
  const finalPool = byDifficulty.length > 0 ? byDifficulty : pool

  return finalPool[Math.floor(Math.random() * finalPool.length)]
}

export async function getNextQuestion(
  studentId: string,
  opts: NextQuestionOptions = {},
): Promise<Question> {
  if (config.useMockData) {
    return delay(await selectNextQuestionLocally(opts), 200)
  }
  const params = new URLSearchParams()
  if (opts.topic) params.set('topic', opts.topic)
  if (opts.subtopic) params.set('subtopic', opts.subtopic)
  if (opts.filter) params.set('filter', opts.filter)
  if (opts.excludeIds?.length) params.set('exclude', opts.excludeIds.join(','))
  const qs = params.toString()
  return request<Question>(
    `/api/next-question/${studentId}${qs ? `?${qs}` : ''}`,
  )
}

/** Fetch a fixed set of questions, e.g. to build a diagnostic assessment. */
export async function getQuestions(count?: number): Promise<Question[]> {
  if (config.useMockData) {
    const MOCK_QUESTIONS = await getDemoQuestions()
    const list = count ? MOCK_QUESTIONS.slice(0, count) : MOCK_QUESTIONS
    return delay(list, 200)
  }
  const qs = count ? `?count=${count}` : ''
  return request<Question[]>(`/api/questions${qs}`)
}

// ---------------------------------------------------------------------------
// Attempts
// ---------------------------------------------------------------------------

/**
 * Placeholder error categoriser used only in mock mode.
 *
 * NOTE: The backend currently uses authored distractor metadata as a
 * transparent baseline; no trained ML error classifier is included yet.
 * This local heuristic is only for offline demonstration mode.
 */
function classifyErrorLocally(
  question: Question,
  timeSpentSeconds: number,
): Attempt['errorCategory'] {
  if (timeSpentSeconds < question.expectedTimeSeconds * 0.4) return 'time-pressure'
  if (timeSpentSeconds > question.expectedTimeSeconds * 1.8) return 'misinterpretation'
  return question.difficulty === 'hard' ? 'conceptual' : 'calculation'
}

export async function submitAttempt(input: AttemptInput): Promise<AttemptResult> {
  if (config.useMockData) {
    const MOCK_QUESTIONS = await getDemoQuestions()
    const question =
      MOCK_QUESTIONS.find((q) => q.id === input.questionId) ?? MOCK_QUESTIONS[0]
    const isCorrect = question.responseType === 'student-produced' ? equalNumeric(input.selectedOptionId ?? '', question.correctOptionId) : input.selectedOptionId === question.correctOptionId
    const attempt: Attempt = {
      id: `att_${Date.now()}`,
      studentId: input.studentId,
      questionId: question.id,
      topic: question.topic,
      difficulty: question.difficulty,
      selectedOptionId: input.selectedOptionId,
      isCorrect,
      timeSpentSeconds: input.timeSpentSeconds,
      errorCategory: isCorrect
        ? null
        : classifyErrorLocally(question, input.timeSpentSeconds),
      createdAt: new Date().toISOString(),
    }
    return delay(
      {
        attempt,
        correctOptionId: question.correctOptionId,
        explanationSteps: question.explanationSteps,
      },
      180,
    )
  }
  return request<AttemptResult>('/api/attempts', {
    method: 'POST',
    body: JSON.stringify(input),
  })
}

// ---------------------------------------------------------------------------
// Insights / sessions / research
// ---------------------------------------------------------------------------

export async function getInsights(studentId: string): Promise<InsightsData> {
  if (config.useMockData) return delay(MOCK_INSIGHTS)
  return request<InsightsData>(`/api/insights/${studentId}`)
}

export async function getSessions(studentId: string): Promise<PracticeSession[]> {
  if (config.useMockData) return delay(MOCK_SESSIONS)
  return request<PracticeSession[]>(`/api/sessions/${studentId}`)
}

export async function getResearch(): Promise<ResearchData> {
  if (config.useMockData) return delay(MOCK_RESEARCH)
  return request<ResearchData>('/api/research')
}

export async function getSampleAssessmentResult(): Promise<AssessmentResult> {
  if (config.useMockData) return delay(MOCK_ASSESSMENT_RESULT)
  return request<AssessmentResult>('/api/assessment/sample')
}
