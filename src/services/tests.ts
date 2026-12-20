import { request } from './api'
import { config } from '@/config/env'
import type { Question, TopicId } from '@/types'

export type TestMode = 'sat' | 'mixed' | 'topic' | 'diagnostic' | 'research-pre' | 'research-post'
export interface TestConfig {
  mode: TestMode
  count: number
  timed: boolean
  durationSeconds: number
  topic?: TopicId
  subtopic?: string
}
export interface Outcome {
  question: Question
  selectedOptionId: string | null
  isCorrect: boolean
  timeSpentSeconds: number
  errorCategory: string | null
}
export interface TestResult {
  totalQuestions: number
  answeredCount: number
  correctCount: number
  accuracy: number
  totalTimeSeconds: number
  topicPerformance: Record<string, { total: number; correct: number }>
  subtopicPerformance: Record<string, { total: number; correct: number }>
  outcomes: Outcome[]
  recommendations: { subtopic: string; title: string; reason: string }[]
  scoreNotice: string
}
export interface TestSession {
  id: string
  studentId: string
  mode: TestMode
  status: 'active' | 'completed'
  moduleIndex: number
  moduleCount: number
  route: string
  questions: Question[]
  answers: Record<string, string | null>
  times: Record<string, number>
  deadline: string | null
  serverNow: string
  result: TestResult | null
  researchVersion?: string
}
const base = () => `/api/tests/${encodeURIComponent(config.defaultStudentId)}`
export const startTest = (settings: TestConfig) => request<TestSession>(base(), { method: 'POST', body: JSON.stringify(settings) })
export const loadTest = (id: string) => request<TestSession>(`${base()}/${encodeURIComponent(id)}`)
export const saveTest = (s: TestSession, answers: TestSession['answers'], times: TestSession['times'], submit = false) =>
  request<TestSession>(`${base()}/${s.id}/${submit ? 'submit' : 'answers'}`, {
    method: submit ? 'POST' : 'PUT', body: JSON.stringify({ moduleIndex: s.moduleIndex, answers, times }),
  })
